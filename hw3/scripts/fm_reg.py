import pandas as pd
import statsmodels.api as sm

from alpha_calc import data_dir, load_three_factors
from dataman import load_mcaps, load_work


from rich import print as rprint

output_dir = data_dir.parent / "outputs"

specs = {
    "rev": ["rev"],
    "skew": ["skew_m1"],
    "size": ["size"],
    "rev_size": ["rev", "size"],
    "skew_size": ["skew_m1", "size"],
    "full": ["rev", "skew_m1", "size"]
    }

def load_fm_data() -> pd.DataFrame:
    mcap = load_mcaps(data_dir)
    work = load_work(data_dir / "tickers.csv", mcap)
    rf = load_three_factors(data_dir)[["RF"]]

    fm_data = work.merge(rf, left_on="date", right_index=True, how="inner")
    fm_data["excess_return"] = fm_data["returns_t+1"] - fm_data["RF"]

    return fm_data

def run_regression(spec: dict, df: pd.DataFrame):
    gammas = []
    for spec_name, x_cols in spec.items():
        for date, month_df in df.groupby("date"):
            reg_df = month_df.dropna(subset=["excess_return"] + x_cols)

            if len(reg_df) <= len(x_cols) + 1:
                continue

            y = reg_df["excess_return"]
            X = reg_df[x_cols]
            X = sm.add_constant(X)
        
            result = sm.OLS(y, X).fit()
            row = result.params.to_dict()
            row["date"] = date
            row["spec"] = spec_name
            row["n_obs"] = int(result.nobs)
            
            gammas.append(row)
    
    gammas_df = pd.DataFrame(gammas)
    return gammas_df


def summarize_gammas(
    gammas_df: pd.DataFrame,
    fm_data: pd.DataFrame,
    spec: dict,
    nw_lags: int = 6,
) -> pd.DataFrame:
    rows = []

    for spec_name, x_cols in spec.items():
        spec_gammas = gammas_df[gammas_df["spec"] == spec_name]
        coef_cols = ["const"] + x_cols

        for coef in coef_cols:
            y = spec_gammas.set_index("date")[coef].dropna()
            X = pd.DataFrame({"const": 1}, index=y.index)
            result = sm.OLS(y, X).fit(
                cov_type="HAC",
                cov_kwds={"maxlags": nw_lags},
            )

            avg_x_std = None
            one_sd_effect = None
            if coef != "const":
                avg_x_std = _average_cross_sectional_std(fm_data, x_cols, coef)
                one_sd_effect = result.params["const"] * avg_x_std

            rows.append(
                {
                    "spec": spec_name,
                    "variable": coef,
                    "avg_gamma": result.params["const"],
                    "nw_tstat": result.tvalues["const"],
                    "nw_pvalue": result.pvalues["const"],
                    "n_months": int(result.nobs),
                    "avg_x_std": avg_x_std,
                    "one_sd_effect": one_sd_effect,
                    "one_sd_effect_pct": (
                        100 * one_sd_effect if one_sd_effect is not None else None
                    ),
                }
            )

    return pd.DataFrame(rows)


def _average_cross_sectional_std(
    fm_data: pd.DataFrame,
    x_cols: list[str],
    variable: str,
) -> float:
    reg_df = fm_data.dropna(subset=["excess_return"] + x_cols)
    return reg_df.groupby("date")[variable].std().mean()

def main():
    
    fm_data = load_fm_data()
    print(fm_data.info())
    print(fm_data.head())
    gammas = run_regression(specs, fm_data)
    summary = summarize_gammas(gammas, fm_data, specs)

    output_dir.mkdir(exist_ok=True)
    gammas.to_csv(output_dir / "fm_monthly_gammas.csv", index=False)
    summary.to_csv(output_dir / "fm_summary.csv", index=False)

    print(gammas.head())
    print(gammas.groupby("spec")["date"].nunique())
    print(summary)
    rprint("[bold red]The End![/bold red]")
    return None


if __name__ == "__main__":
    main()

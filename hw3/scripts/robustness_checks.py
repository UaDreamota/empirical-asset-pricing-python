from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

from alpha_calc import (
    data_dir,
    inter_quantile_func,
    load_liq,
    load_momentum_factor,
    load_three_factors,
)
from dataman import calculate_quantiles, load_mcaps


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"
NW_LAGS = 6

SKEW_WINDOWS = {
    "skew_1m": (21, 15),
    "skew_3m": (63, 40),
    "skew_6m": (126, 80),
    "skew_12m": (252, 160),
}

REV_WINDOWS = {
    "rev_1m": 1,
    "rev_3m": 3,
    "rev_6m": 6,
    "rev_12m": 12,
}


def load_robustness_work() -> pd.DataFrame:
    prices = pd.read_csv(data_dir / "tickers.csv", header=[0, 1], index_col=0)
    prices.index = pd.to_datetime(prices.index, errors="coerce")
    prices = prices[prices.index.notna()].sort_index()

    close = prices["Close"].copy()
    close.columns.name = "ticker"
    close.index.name = "date"

    daily_returns = close.pct_change()
    monthly_close = close.resample("ME").last()
    monthly_returns = monthly_close.pct_change()
    future_returns = monthly_returns.shift(-1)

    mcaps = load_mcaps(data_dir).reindex(monthly_close.index)
    mcap_lag = mcaps.shift(1)

    pieces = {
        "returns_t+1": future_returns.stack(),
        "mcap": mcaps.stack(),
        "mcap_lag": mcap_lag.stack(),
    }

    for name, (window, min_periods) in SKEW_WINDOWS.items():
        pieces[name] = (
            daily_returns.rolling(window=window, min_periods=min_periods)
            .skew()
            .resample("ME")
            .last()
            .stack()
        )

    for name, window in REV_WINDOWS.items():
        pieces[name] = (
            (1 + monthly_returns)
            .rolling(window=window, min_periods=window)
            .apply(np.prod, raw=True)
            .sub(1)
            .mul(100)
            .stack()
        )

    work = pd.concat(pieces, axis=1).reset_index()
    work["date"] = pd.to_datetime(work["date"])
    work["ticker"] = work["ticker"].astype(str)
    work["mcap"] = pd.to_numeric(work["mcap"], errors="coerce")
    work["mcap_lag"] = pd.to_numeric(work["mcap_lag"], errors="coerce")
    work["size"] = np.log(work["mcap"].where(work["mcap"] > 0) * 10**9)
    return work


def build_sort_master(work: pd.DataFrame, factor: str) -> pd.DataFrame:
    sorted_work = calculate_quantiles(work.copy(), ["size", factor])
    ew = inter_quantile_func(sorted_work, "equal_weight", factor).add_prefix("ew_")
    vw = inter_quantile_func(sorted_work, "value_weight", factor).add_prefix("vw_")

    factors = pd.concat(
        [
            load_three_factors(data_dir),
            load_momentum_factor(data_dir),
            load_liq(data_dir)[["Agg_Liq"]],
            ew,
            vw,
        ],
        axis=1,
        join="inner",
    )

    for weight in ["ew", "vw"]:
        size_spreads = [
            f"{weight}_size3_minus_size1_{factor}_q{q}"
            for q in [1, 2, 3]
        ]
        factor_spreads = [
            f"{weight}_{factor}_q3_minus_q1_size{q}"
            for q in [1, 2, 3]
        ]
        factors[f"{weight}_size3_minus_size1_{factor}_avg"] = factors[size_spreads].mean(axis=1)
        factors[f"{weight}_{factor}_q3_minus_q1_size_avg"] = factors[factor_spreads].mean(axis=1)

    return factors


def spread_and_alpha_rows(master: pd.DataFrame, factor: str) -> list[dict]:
    factor_cols = ["Mkt-RF", "SMB", "HML", "Mom", "Agg_Liq"]
    spread_cols = [
        col
        for col in master.columns
        if col.startswith(("ew_", "vw_")) and "minus" in col
    ]

    rows = []
    for col in spread_cols:
        y = master[col] - master["RF"]
        const = pd.DataFrame({"const": 1}, index=master.index)
        mean_fit = sm.OLS(y, const, missing="drop").fit(
            cov_type="HAC",
            cov_kwds={"maxlags": NW_LAGS},
        )

        X = sm.add_constant(master[factor_cols])
        alpha_fit = sm.OLS(y, X, missing="drop").fit(
            cov_type="HAC",
            cov_kwds={"maxlags": NW_LAGS},
        )

        rows.append(
            {
                "sort_factor": factor,
                "portfolio": col,
                "mean_pct": 100 * mean_fit.params["const"],
                "mean_t": mean_fit.tvalues["const"],
                "alpha_pct": 100 * alpha_fit.params["const"],
                "alpha_t": alpha_fit.tvalues["const"],
                "n_obs": int(alpha_fit.nobs),
            }
        )
    return rows


def run_fama_macbeth_full_specs(work: pd.DataFrame) -> pd.DataFrame:
    rf = load_three_factors(data_dir)[["RF"]]
    fm_data = work.merge(rf, left_on="date", right_index=True, how="inner")
    fm_data["excess_return"] = fm_data["returns_t+1"] - fm_data["RF"]

    rows = []
    for rev_var in REV_WINDOWS:
        for skew_var in SKEW_WINDOWS:
            x_cols = [rev_var, skew_var, "size"]
            gammas = []
            for date, month_df in fm_data.groupby("date"):
                reg_df = month_df.dropna(subset=["excess_return"] + x_cols)
                if len(reg_df) <= len(x_cols) + 1:
                    continue
                y = reg_df["excess_return"]
                X = sm.add_constant(reg_df[x_cols])
                result = sm.OLS(y, X).fit()
                row = result.params.to_dict()
                row["date"] = date
                row["n_obs"] = int(result.nobs)
                gammas.append(row)

            gammas_df = pd.DataFrame(gammas)
            for coef in ["const"] + x_cols:
                series = gammas_df.set_index("date")[coef].dropna()
                X = pd.DataFrame({"const": 1}, index=series.index)
                result = sm.OLS(series, X).fit(
                    cov_type="HAC",
                    cov_kwds={"maxlags": NW_LAGS},
                )

                avg_x_std = np.nan
                one_sd_effect_pct = np.nan
                if coef != "const":
                    reg_df = fm_data.dropna(subset=["excess_return"] + x_cols)
                    avg_x_std = reg_df.groupby("date")[coef].std().mean()
                    one_sd_effect_pct = 100 * result.params["const"] * avg_x_std

                rows.append(
                    {
                        "rev_var": rev_var,
                        "skew_var": skew_var,
                        "variable": coef,
                        "avg_gamma_pct": 100 * result.params["const"],
                        "nw_t": result.tvalues["const"],
                        "one_sd_effect_pct": one_sd_effect_pct,
                        "n_months": int(result.nobs),
                        "avg_n": gammas_df["n_obs"].mean(),
                    }
                )

    return pd.DataFrame(rows)


def print_portfolio_results(rows: list[dict]) -> None:
    df = pd.DataFrame(rows)
    df = df.sort_values(["sort_factor", "portfolio"])
    print("\n=== Portfolio Robustness: 3-1 Spreads and FFCPS Alphas ===")
    print(
        df.to_string(
            index=False,
            formatters={
                "mean_pct": "{:.2f}".format,
                "mean_t": "{:.2f}".format,
                "alpha_pct": "{:.2f}".format,
                "alpha_t": "{:.2f}".format,
            },
        )
    )


def print_fm_results(df: pd.DataFrame) -> None:
    print("\n=== Fama-MacBeth Robustness: Full Specs Only ===")
    for (rev_var, skew_var), spec_df in df.groupby(["rev_var", "skew_var"], sort=True):
        compact = spec_df[["variable", "avg_gamma_pct", "nw_t", "one_sd_effect_pct", "n_months", "avg_n"]]
        print(f"\nFull spec: excess_return ~ {rev_var} + {skew_var} + size")
        print(
            compact.to_string(
                index=False,
                formatters={
                    "avg_gamma_pct": "{:.3f}".format,
                    "nw_t": "{:.2f}".format,
                    "one_sd_effect_pct": "{:.3f}".format,
                    "avg_n": "{:.0f}".format,
                },
            )
        )


def main() -> None:
    work = load_robustness_work()

    portfolio_rows = []
    for factor in list(REV_WINDOWS) + list(SKEW_WINDOWS):
        master = build_sort_master(work, factor)
        portfolio_rows.extend(spread_and_alpha_rows(master, factor))

    fm_results = run_fama_macbeth_full_specs(work)

    print_portfolio_results(portfolio_rows)
    print_fm_results(fm_results)


if __name__ == "__main__":
    main()

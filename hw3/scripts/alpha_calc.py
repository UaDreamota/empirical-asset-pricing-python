from pathlib import Path
import numpy as np

import pandas as pd
import statsmodels.api as sm

from rich import print as rprint

from dataman import load_work, load_mcaps, calculate_quantiles

BASE_DIR = Path(__file__).resolve().parent.parent
df_rand_path = BASE_DIR / "data" / "assigned_random_stocks.csv"
data_dir = BASE_DIR / "data"
output_dir = BASE_DIR / "outputs"

def vwret(df: pd.DataFrame):
    return np.average(df["returns_t+1"], weights=df["mcap_lag"])

def load_three_factors(data_dir: str):
    df = pd.read_csv(f"{data_dir}/F-F_Research_Data_Factors.csv", skiprows=3)
    df = df.rename(columns={df.columns[0]: "date"})
    date_str = df["date"].astype(str).str.strip()
    df = df[date_str.str.fullmatch(r"\d{6}")].copy()
    df["date"] = pd.to_datetime(df["date"].astype(str).str.strip(), format="%Y%m")
    df["date"] = df["date"] + pd.offsets.MonthEnd(0)
    factor_cols = ["Mkt-RF", "SMB", "HML", "RF"]
    df[factor_cols] = df[factor_cols].apply(pd.to_numeric, errors="coerce")
    df[factor_cols] = df[factor_cols] / 100
    df = df.replace([-99.99 / 100, -999 / 100], np.nan)
    df = df[df["date"] > pd.Timestamp("2010-01")]
    df = df.set_index("date")[factor_cols].sort_index()
    three_factor_df = df 
    return three_factor_df

def load_momentum_factor(data_dir: str):
    df = pd.read_csv(f"{data_dir}/F-F_Momentum_Factor.csv", skiprows=13)
    df = df.rename(columns={df.columns[0]: "date"})
    date_str = df["date"].astype(str).str.strip()
    df = df[date_str.str.fullmatch(r"\d{6}")].copy()
    df["date"] = pd.to_datetime(df["date"].astype(str).str.strip(), format="%Y%m")
    df["date"] = df["date"] + pd.offsets.MonthEnd(0)
    df["Mom"] = pd.to_numeric(df["Mom"], errors="coerce") / 100
    df = df.replace([-99.99 / 100, -999 / 100], np.nan)
    df = df[df["date"] > pd.Timestamp("2010-01")]
    return df.set_index("date")[["Mom"]].sort_index()

def load_liq(dir: str):
    df = pd.read_csv(f"{dir}/monthly_liquidity.csv")
    df = df.rename(columns={"Month":"date"})
    df["date"] = pd.to_datetime(df["date"].astype(str), format="%Y%m")
    df["date"] = df["date"] + pd.offsets.MonthEnd(0)
    final_liq = df[df["date"] > pd.Timestamp("2010-01")] 
    final_liq = final_liq.set_index("date").sort_index()
    
    return final_liq

def inter_quantile_func(
    dataframe: pd.DataFrame,
    weight_type: str,
    second_factor: str | None = None,
) -> pd.DataFrame:
    if weight_type not in ["equal_weight", "value_weight"]:
        raise ValueError("weight_type should be either equal_weight or value_weight")

    if "size_quantile" not in dataframe.columns:
        raise ValueError("dataframe must contain size_quantile")

    second_factor_quantile = _get_second_factor_quantile(dataframe, second_factor)
    second_factor_name = second_factor_quantile.removesuffix("_quantile")
    group_cols = ["date", "size_quantile", second_factor_quantile]

    required_cols = group_cols + ["returns_t+1"]
    if weight_type == "value_weight":
        required_cols.append("mcap_lag")

    df = dataframe.dropna(subset=required_cols)

    if weight_type == "equal_weight":
        grouped_returns = df.groupby(group_cols)["returns_t+1"].mean()
    else:
        grouped_returns = df.groupby(group_cols).apply(vwret)

    ports = grouped_returns.unstack(["size_quantile", second_factor_quantile])
    ports.columns = [
        f"size{int(size_q)}_{second_factor_name}_q{int(factor_q)}"
        for size_q, factor_q in ports.columns
    ]

    ports = _add_high_minus_low_ports(
        ports,
        grouped_returns,
        second_factor_quantile,
        second_factor_name,
    )

    return ports.sort_index()


def _add_high_minus_low_ports(
    ports: pd.DataFrame,
    grouped_returns: pd.Series,
    second_factor_quantile: str,
    second_factor_name: str,
) -> pd.DataFrame:
    sorted_returns = grouped_returns.unstack(["size_quantile", second_factor_quantile])
    size_quantiles = sorted(sorted_returns.columns.get_level_values("size_quantile").unique())
    second_factor_quantiles = sorted(
        sorted_returns.columns.get_level_values(second_factor_quantile).unique()
    )

    low_size = size_quantiles[0]
    high_size = size_quantiles[-1]
    low_factor = second_factor_quantiles[0]
    high_factor = second_factor_quantiles[-1]

    for factor_q in second_factor_quantiles:
        ports[f"size{int(high_size)}_minus_size{int(low_size)}_{second_factor_name}_q{int(factor_q)}"] = (
            sorted_returns[(high_size, factor_q)] - sorted_returns[(low_size, factor_q)]
        )

    for size_q in size_quantiles:
        ports[f"{second_factor_name}_q{int(high_factor)}_minus_q{int(low_factor)}_size{int(size_q)}"] = (
            sorted_returns[(size_q, high_factor)] - sorted_returns[(size_q, low_factor)]
        )

    return ports


def _get_second_factor_quantile(
    dataframe: pd.DataFrame,
    second_factor: str | None,
) -> str:
    if second_factor is not None:
        quantile_col = f"{second_factor}_quantile"
        if quantile_col in dataframe.columns:
            return quantile_col
        if second_factor in dataframe.columns and second_factor.endswith("_quantile"):
            return second_factor
        raise ValueError(f"dataframe must contain {quantile_col}")

    factor_quantiles = [
        col
        for col in dataframe.columns
        if col.endswith("_quantile") and col != "size_quantile"
    ]

    if len(factor_quantiles) != 1:
        raise ValueError(
            "second_factor is required when dataframe has zero or multiple non-size quantile columns"
        )

    return factor_quantiles[0]

def prepare_inter_quantiles(work_df: pd.DataFrame):
    work = work_df.copy()

    size_rev = calculate_quantiles(work, ["size", "rev"])
    size_skew = calculate_quantiles(work, ["size", "skew_m1"])

    size_rev_equal = inter_quantile_func(size_rev, "equal_weight", "rev")
    size_rev_value = inter_quantile_func(size_rev, "value_weight", "rev")
    size_skew_equal = inter_quantile_func(size_skew, "equal_weight", "skew_m1")
    size_skew_value = inter_quantile_func(size_skew, "value_weight", "skew_m1")

    return {
        "size_rev_equal": size_rev_equal,
        "size_rev_value": size_rev_value,
        "size_skew_equal": size_skew_equal,
        "size_skew_value": size_skew_value,
    }

def zip_three(
    ff_df: pd.DataFrame,
    inter_quantile_dict: dict,
    liq_df: pd.DataFrame,
    mom_df: pd.DataFrame,
):
    ff = ff_df 
    iq_df = inter_quantile_dict
    liq = liq_df
    

    size_rev_equal = _rename_inter_quantile_columns(iq_df["size_rev_equal"], "ew")
    size_rev_value = _rename_inter_quantile_columns(iq_df["size_rev_value"], "vw")
    
    size_skew_equal = _rename_inter_quantile_columns(iq_df["size_skew_equal"], "ew")
    size_skew_value = _rename_inter_quantile_columns(iq_df["size_skew_value"], "vw")

    ff.index.name = "date"
    liq.index.name = "date"
    mom_df.index.name = "date"
   
    liq = liq["Agg_Liq"]
    

    factors = pd.concat(
        [
            ff,
            liq,
            mom_df,
            size_rev_value,
            size_rev_equal,
            size_skew_value,
            size_skew_equal,
        ],
        axis=1,
        join="inner",
    )
    factors = _add_average_spread_columns(factors)
     
    return factors


def _rename_inter_quantile_columns(df: pd.DataFrame, prefix: str) -> pd.DataFrame:
    return df.add_prefix(f"{prefix}_")


def _add_average_spread_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    for weight in ["vw", "ew"]:
        for factor in ["rev", "skew_m1"]:
            size_spreads = [
                f"{weight}_size3_minus_size1_{factor}_q{quantile}"
                for quantile in [1, 2, 3]
            ]
            factor_spreads = [
                f"{weight}_{factor}_q3_minus_q1_size{quantile}"
                for quantile in [1, 2, 3]
            ]

            df[f"{weight}_size3_minus_size1_{factor}_avg"] = df[size_spreads].mean(axis=1)
            df[f"{weight}_{factor}_q3_minus_q1_size_avg"] = df[factor_spreads].mean(axis=1)

    return df


def finding_alpha(master_reg: pd.DataFrame, nw_lags: int = 6) -> pd.DataFrame:
    return_cols = [
        col
        for col in master_reg.columns
        if col.startswith(("ew_", "vw_")) and "minus" in col
    ]
    factor_cols = ["Mkt-RF", "SMB", "HML", "Mom", "Agg_Liq"]

    alpha_rows = []

    for col in return_cols:
        y = master_reg[col] - master_reg["RF"]
        X = master_reg[factor_cols]
        X = sm.add_constant(X)
        
        results = sm.OLS(y, X, missing="drop").fit(
            cov_type="HAC",
            cov_kwds={"maxlags": nw_lags},
        )
        alpha_rows.append(
            {
                "portfolio": col,
                "alpha": results.params["const"],
                "alpha_tstat": results.tvalues["const"],
                "alpha_pvalue": results.pvalues["const"],
                "n_obs": int(results.nobs),
                "r_squared": results.rsquared,
            }
        )

    return pd.DataFrame(alpha_rows)


def finding_excess_return_stats(master_reg: pd.DataFrame, nw_lags: int = 6) -> pd.DataFrame:
    return_cols = [
        col
        for col in master_reg.columns
        if col.startswith(("ew_", "vw_"))
    ]

    return_rows = []

    for col in return_cols:
        y = master_reg[col] - master_reg["RF"]
        X = pd.DataFrame({"const": 1}, index=master_reg.index)

        results = sm.OLS(y, X, missing="drop").fit(
            cov_type="HAC",
            cov_kwds={"maxlags": nw_lags},
        )
        return_rows.append(
            {
                "portfolio": col,
                "mean_excess_return": results.params["const"],
                "mean_tstat": results.tvalues["const"],
                "mean_pvalue": results.pvalues["const"],
                "n_obs": int(results.nobs),
            }
        )

    return pd.DataFrame(return_rows)


def main():
    
    
    ff = load_three_factors(data_dir)
    mom = load_momentum_factor(data_dir)
    # print(ff.head())
    liq = load_liq(data_dir)
    # print(liq.head())
    mcap = load_mcaps(data_dir)
    work = load_work(data_dir/"tickers.csv", mcap)
    print(work.head())
    inter_quantiles = prepare_inter_quantiles(work)
    # print(inter_quantiles["size_rev_value"].info())
    print(inter_quantiles["size_skew_value"].info())
    master_reg = zip_three(ff, inter_quantiles, liq, mom)
    # print(master_reg.info())
    alphas = finding_alpha(master_reg)
    print(alphas.head(25))
    output_dir.mkdir(exist_ok=True)
    alphas.to_csv(output_dir / "alphas.csv", index=False)
    rprint("[bold red]The End![/bold red]")
    return None

if __name__ == "__main__":
    main()

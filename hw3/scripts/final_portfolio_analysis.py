import pandas as pd
import statsmodels.api as sm

from alpha_calc import (
    data_dir,
    finding_alpha,
    finding_excess_return_stats,
    load_liq,
    load_momentum_factor,
    load_three_factors,
    prepare_inter_quantiles,
    zip_three,
)
from dataman import load_mcaps, load_work


def build_master_reg() -> pd.DataFrame:
    ff = load_three_factors(data_dir)
    mom = load_momentum_factor(data_dir)
    liq = load_liq(data_dir)
    mcap = load_mcaps(data_dir)
    work = load_work(data_dir / "tickers.csv", mcap)
    inter_quantiles = prepare_inter_quantiles(work)
    return zip_three(ff, inter_quantiles, liq, mom)


def build_results(master_reg: pd.DataFrame | None = None) -> dict:
    if master_reg is None:
        master_reg = build_master_reg()

    excess_stats = finding_excess_return_stats(master_reg)
    alphas = finding_alpha(master_reg)

    return {
        "master_reg": master_reg,
        "excess_stats": excess_stats,
        "alphas": alphas,
        "ew_size_rev": build_table(master_reg, excess_stats, alphas, "ew", "rev"),
        "vw_size_rev": build_table(master_reg, excess_stats, alphas, "vw", "rev"),
        "ew_size_skew": build_table(master_reg, excess_stats, alphas, "ew", "skew_m1"),
        "vw_size_skew": build_table(master_reg, excess_stats, alphas, "vw", "skew_m1"),
    }


def build_table(
    master_reg: pd.DataFrame,
    excess_stats: pd.DataFrame,
    alphas: pd.DataFrame,
    weight: str,
    factor: str,
) -> pd.DataFrame:
    rows = [
        "Size 1",
        "Size 2",
        "Size 3",
        "Size Avg",
        "Size 3-1",
        "Size 3-1 alpha",
        f"{factor} 3-1",
        f"{factor} 3-1 alpha",
    ]
    cols = [f"{factor} 1", f"{factor} 2", f"{factor} 3", f"{factor} Avg"]
    table = pd.DataFrame(index=rows, columns=cols, dtype=object)

    for size_q in [1, 2, 3]:
        size_ports = []

        for factor_q in [1, 2, 3]:
            port = f"{weight}_size{size_q}_{factor}_q{factor_q}"
            table.loc[f"Size {size_q}", f"{factor} {factor_q}"] = excess_cell(
                excess_stats,
                port,
            )
            size_ports.append(port)

        table.loc[f"Size {size_q}", f"{factor} Avg"] = average_excess_cell(
            master_reg,
            size_ports,
        )

    for factor_q in [1, 2, 3]:
        factor_ports = [
            f"{weight}_size{size_q}_{factor}_q{factor_q}"
            for size_q in [1, 2, 3]
        ]
        table.loc["Size Avg", f"{factor} {factor_q}"] = average_excess_cell(
            master_reg,
            factor_ports,
        )

        spread = f"{weight}_size3_minus_size1_{factor}_q{factor_q}"
        table.loc["Size 3-1", f"{factor} {factor_q}"] = excess_cell(excess_stats, spread)
        table.loc["Size 3-1 alpha", f"{factor} {factor_q}"] = alpha_cell(alphas, spread)

    all_base_ports = [
        f"{weight}_size{size_q}_{factor}_q{factor_q}"
        for size_q in [1, 2, 3]
        for factor_q in [1, 2, 3]
    ]
    table.loc["Size Avg", f"{factor} Avg"] = average_excess_cell(master_reg, all_base_ports)

    size_avg_spread = f"{weight}_size3_minus_size1_{factor}_avg"
    table.loc["Size 3-1", f"{factor} Avg"] = excess_cell(excess_stats, size_avg_spread)
    table.loc["Size 3-1 alpha", f"{factor} Avg"] = alpha_cell(alphas, size_avg_spread)

    for size_q in [1, 2, 3]:
        spread = f"{weight}_{factor}_q3_minus_q1_size{size_q}"
        table.loc[f"{factor} 3-1", f"{factor} {size_q}"] = excess_cell(
            excess_stats,
            spread,
        )
        table.loc[f"{factor} 3-1 alpha", f"{factor} {size_q}"] = alpha_cell(
            alphas,
            spread,
        )

    factor_avg_spread = f"{weight}_{factor}_q3_minus_q1_size_avg"
    table.loc[f"{factor} 3-1", f"{factor} Avg"] = excess_cell(
        excess_stats,
        factor_avg_spread,
    )
    table.loc[f"{factor} 3-1 alpha", f"{factor} Avg"] = alpha_cell(
        alphas,
        factor_avg_spread,
    )

    return table


def excess_cell(excess_stats: pd.DataFrame, portfolio: str) -> str:
    row = excess_stats.loc[excess_stats["portfolio"] == portfolio].iloc[0]
    return format_cell(row["mean_excess_return"], row["mean_tstat"])


def alpha_cell(alphas: pd.DataFrame, portfolio: str) -> str:
    row = alphas.loc[alphas["portfolio"] == portfolio].iloc[0]
    return format_cell(row["alpha"], row["alpha_tstat"])


def average_excess_cell(master_reg: pd.DataFrame, portfolios: list[str]) -> str:
    returns = master_reg[portfolios].mean(axis=1)
    excess_returns = returns - master_reg["RF"]
    X = pd.DataFrame({"const": 1}, index=master_reg.index)
    result = sm.OLS(excess_returns, X, missing="drop").fit(
        cov_type="HAC",
        cov_kwds={"maxlags": 6},
    )
    return format_cell(result.params["const"], result.tvalues["const"])


def format_cell(value: float, tstat: float) -> str:
    return f"{100 * value:.2f} ({tstat:.2f})"


def main() -> None:
    results = build_results()
    output_dir = data_dir.parent / "outputs"
    output_dir.mkdir(exist_ok=True)

    table_text = []

    for name in ["ew_size_rev", "vw_size_rev", "ew_size_skew", "vw_size_skew"]:
        table_text.append(f"\n{name}")
        table_text.append(results[name].to_string())

    output = "\n".join(table_text)
    print(output)

    (output_dir / "portfolio_analysis_tables.txt").write_text(output)


if __name__ == "__main__":
    main()

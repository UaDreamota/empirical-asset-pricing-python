from pathlib import Path

import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
df_rand_path = BASE_DIR / "data" / "assigned_random_stocks.csv"
data_dir = BASE_DIR / "data"


def load_mcaps(folder_directory: Path):
    dfs = []

    for file in sorted(folder_directory.glob("*mcap.csv")):
        df = pd.read_csv(file, index_col=0)
        dfs.append(df)

    if not dfs:
        raise FileNotFoundError(f"No *_mcap.csv files found in {folder_directory}")

    mcap_long = pd.concat(dfs, ignore_index=True)
    mcap_long["date"] = pd.to_datetime(mcap_long["date"], errors="coerce")
    mcap_long["market_cap"] = pd.to_numeric(mcap_long["market_cap"], errors="coerce")
    mcap_long = mcap_long.dropna(subset=["date", "ticker", "market_cap"])

    mcap_wide = mcap_long.pivot_table(
        index="date",
        columns="ticker",
        values="market_cap",
        aggfunc="last",
    ).sort_index()
    mcap_wide.index.name = "date"
    mcap_wide.columns.name = "ticker"

    return mcap_wide.resample("ME").last()

def load_work(price_dir: str, mcaps: pd.DataFrame):
    df = pd.read_csv(price_dir, header=[0, 1], index_col=0)

    df.index = pd.to_datetime(df.index, errors="coerce")
    df = df[df.index.notna()]
    df = df.sort_index()
    mcaps.index = pd.to_datetime(mcaps.index, errors="coerce")
    mcaps = mcaps[mcaps.index.notna()]
    mcaps = mcaps.sort_index()
    
    close_df = df["Close"].copy()
    close_df.columns.name = "ticker"
    close_df.index.name = "date"
    
    mcaps.columns.name = "ticker"
    mcaps.index.name = "date"
    
    daily_returns_df = close_df.pct_change()
    skew_m1 = daily_returns_df.rolling(window=21, min_periods=15).skew()
    skew_m3 = daily_returns_df.rolling(window=63, min_periods=40).skew()
   
    
    monthly_skew_m1 = skew_m1.resample("ME").last()
    monthly_skew_m3 = skew_m3.resample("ME").last()

    monthly_close_df = close_df.resample("ME").last()
    mcaps = mcaps.reindex(monthly_close_df.index)
    mcap_lag = mcaps.shift(1)
    monthly_returns_df = monthly_close_df.pct_change()
    momentum_df = (
    (1 + monthly_returns_df)
    .rolling(window=11, min_periods=8)
    .apply(np.prod, raw=True)
    .sub(1)
    .shift(2)
)
    rev_df = 100 * monthly_returns_df 
    future_returns = monthly_returns_df.shift(-1)
    panel = pd.concat(
    {   
        "returns_t+1": future_returns.stack(),
        "rev": rev_df.stack(),
        "mom": momentum_df.stack(),
        "skew_m1": monthly_skew_m1.stack(),
        "skew_m3": monthly_skew_m3.stack(),
        "mcap": mcaps.stack(),
        "mcap_lag": mcap_lag.stack(),
    }, axis=1).reset_index()

    panel["date"] = pd.to_datetime(panel["date"])
    panel["ticker"] = panel["ticker"].astype(str)
    panel["mcap"] = pd.to_numeric(panel["mcap"], errors="coerce")
    panel["mcap_lag"] = pd.to_numeric(panel["mcap_lag"], errors="coerce")
    positive_mcap = panel["mcap"].where(panel["mcap"] > 0)
    panel["size"] = np.log(positive_mcap * 10**9)
    return panel 

def calculate_quantiles(df: pd.DataFrame, variables: list) -> pd.DataFrame: 
    if len(variables) != 2:
        raise ValueError("There should be excatly two sort variables!") 
    
    final_df = df.copy()

    for i, variable in enumerate(variables, start=1):
        grouped = final_df.groupby("date")[variable]
        final_df[f"breakpoint30_{i}"] = grouped.transform(lambda x: x.quantile(0.3))
        final_df[f"breakpoint70_{i}"] = grouped.transform(lambda x: x.quantile(0.7))

        labels = np.select(
            [
                final_df[variable] <= final_df[f"breakpoint30_{i}"],
                final_df[variable] <= final_df[f"breakpoint70_{i}"],
            ],
            [1, 2],
            default=3,
        ).astype(float)
        labels[final_df[variable].isna()] = np.nan
        final_df[f"{variable}_quantile"] = labels
    return final_df
def data_engineer(df: pd.DataFrame):
   pass 

def main():
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 200)
    pd.set_option("display.max_colwidth", None)

    #tests:
    print("Hello!")
    print(BASE_DIR)
    mcap = load_mcaps(data_dir)
    # print(mcap.head(-5))
    open = load_work(f"{data_dir}/tickers.csv", mcap)
    
    # print(open[open["ticker"] == "LOW"].head(15))
    
    print(open.sample(15))
    #trial
    pass

if __name__ == "__main__":
    main()

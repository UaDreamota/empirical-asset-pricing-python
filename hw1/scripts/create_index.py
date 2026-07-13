from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

from markowitz import load_work, load_split_gold

BASE_DIR = Path(__file__).resolve().parent.parent
price_path = BASE_DIR / "data" / "tickers.csv"
df_rand_path = BASE_DIR / "data" / "assigned_random_stocks.csv"
mcap_dir = BASE_DIR / "data"


# It's ok to have the divisor as 20, the data is closed_adjusted by default so we don't need to do anything with it.
def create_price_weighted(prices_df):
    prices_df["price_sum"] = prices_df.sum(axis=1)
    prices_df["price_index"] = prices_df["price_sum"] / 20
    return prices_df


def create_equally_weighted(prices_df):
    prices_df["equal_weight_sum"] = prices_df.mean(axis=1)
    return prices_df


def load_mcaps(folder_directory: str):
    dfs = []

    for file in folder_directory.glob("*mcap.csv"):
        df = pd.read_csv(file)
        dfs.append(df)

    mcap_long = pd.concat(dfs, ignore_index=True)
    return mcap_long


# Some of the caps are zero for some time periods of stocks
def create_capitalization_weighted(prices_df, mcaps_df):
    mcap_data = mcaps_df[["date", "market_cap", "ticker"]].copy()
    mcap_data["date"] = pd.to_datetime(mcap_data["date"], errors="coerce")
    mcap_data = mcap_data.dropna(subset=["date", "market_cap", "ticker"])

    mcap_wide = mcap_data.pivot(index="date", columns="ticker", values="market_cap")
    mcap_wide = mcap_wide.reindex(prices_df.index)
    mcap_wide = mcap_wide.reindex(columns=prices_df.columns)
    mcap_wide = mcap_wide.where(mcap_wide > 0)
    mcap_wide = mcap_wide.where(prices_df.notna())

    cap_sum = mcap_wide.sum(axis=1)
    first_value = cap_sum.replace(0, pd.NA).dropna().iloc[0]
    prices_df["cap_weighted"] = (cap_sum / first_value) * 100
    return prices_df


def main():
    gold, pf1, pf2 = load_split_gold(df_rand_path)
    pf1_open, pf1_close, pf2_open, pf2_close = load_work(price_path, pf1, pf2)
    mcaps = load_mcaps(mcap_dir)
    index_stocks = pd.concat([pf1_close, pf2_close], axis=1, join="outer")

    sum_df = create_price_weighted(index_stocks)
    sum_df = create_equally_weighted(sum_df)
    sum_df = create_capitalization_weighted(sum_df, mcaps)
    print(sum_df.sample(7))
    print(mcaps.head())
    plt.style.use("dark_background")
    plt.figure(figsize=(10,6))
    plt.plot(sum_df.index, sum_df["equal_weight_sum"], label="Equal Weight Index", c="magenta")
    plt.plot(sum_df.index, sum_df["price_index"], label="Price Weighted Index", c="aquamarine")
    plt.plot(sum_df.index, sum_df["cap_weighted"], label="Capitalization Weighted Index", c="salmon")
    plt.legend()
    plt.show()

    return None


if __name__ == "__main__":
    main()

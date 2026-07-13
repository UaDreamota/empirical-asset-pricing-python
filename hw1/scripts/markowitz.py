from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from pypfopt import EfficientFrontier

# important directories
BASE_DIR = Path(__file__).resolve().parent.parent
df_rand_path = BASE_DIR / "data" / "assigned_random_stocks.csv"
out_path = BASE_DIR / "data" 
price_path = BASE_DIR / "data" / "tickers.csv"


def load_split_gold(directory):
    df = pd.read_csv(directory)
    pf_1 = df["x"].iloc[:10].tolist()
    pf_2 = df["x"].iloc[10:].tolist()
    return df, pf_1, pf_2 

def load_work(price_dir: str, pf1: list, pf2: list):
    df = pd.read_csv(price_dir, header=[0, 1], index_col=0)

    df.index = pd.to_datetime(df.index, errors="coerce")
    df = df[df.index.notna()]
    df = df.sort_index()

    open_df = df["Open"]
    close_df = df["Close"]

    pf1_cols = [ticker for ticker in pf1 if ticker in close_df.columns]
    pf2_cols = [ticker for ticker in pf2 if ticker in close_df.columns]

    pf1_open = open_df[pf1_cols]
    pf1_close = close_df[pf1_cols]

    pf2_open = open_df[pf2_cols]
    pf2_close = close_df[pf2_cols]

    return pf1_open, pf1_close, pf2_open, pf2_close

def data_engineer(
    close_df: pd.DataFrame,
    open_df: pd.DataFrame | None = None,
    method: str = "close_to_close",
):
    '''
    Creates montly returns
    '''
    close_monthly = close_df.groupby(close_df.index.to_period("M")).last()

    if method == "close_to_close":
        monthly_returns = close_monthly.pct_change().dropna()
        return monthly_returns

    if method == "open_to_close":
        if open_df is None:
            raise ValueError("Need open_df for open_to_close returns")

        open_monthly = open_df.groupby(open_df.index.to_period("M")).first()
        monthly_returns = ((close_monthly - open_monthly) / open_monthly).dropna()
        return monthly_returns

    raise ValueError("Unknown method")

def calculate_moments(df: pd.DataFrame):
    mu = df.mean()
    S = df.cov()
    return mu, S

def calculate_asset_stats(returns_df: pd.DataFrame):
    mu, S = calculate_moments(returns_df)
    asset_returns = mu
    asset_vol = pd.Series(np.sqrt(np.diag(S)), index=S.index)
    return asset_returns, asset_vol

def compute_gmvp(returns_df: pd.DataFrame):
    mu, S = calculate_moments(returns_df)

    ef = EfficientFrontier(mu, S)
    ef.min_volatility()

    weights = ef.clean_weights()
    exp_ret, vol, sharpe = ef.portfolio_performance()

    return {
        "mu": mu,
        "S": S,
        "weights": weights,
        "ret": exp_ret, "vol": vol,
        "sharpe": sharpe,
    }

def plot_frontiers(
    pf1_returns: pd.DataFrame,
    pf2_returns: pd.DataFrame,
    title: str = "Efficient Frontiers",
):
    pf1_risk, pf1_ret, gmvp1 = build_frontier(pf1_returns)
    pf2_risk, pf2_ret, gmvp2 = build_frontier(pf2_returns)
    
    pf1_asset_ret, pf1_asset_vol = calculate_asset_stats(pf1_returns)
    pf2_asset_ret, pf2_asset_vol = calculate_asset_stats(pf2_returns)
     
    plt.style.use("dark_background")
    plt.figure(figsize=(10, 6))

    plt.plot(pf1_risk, pf1_ret, label="Portfolio 1 frontier", c="magenta")
    plt.plot(pf2_risk, pf2_ret, label="Portfolio 2 frontier", c="green")

    plt.scatter(gmvp1["vol"], gmvp1["ret"], label="Portfolio 1 GMVP", c="magenta")
    plt.scatter(gmvp2["vol"], gmvp2["ret"], label="Portfolio 2 GMVP", c="green")
   
    # Assets on graph - portfolio 1
    plt.scatter(pf1_asset_vol, pf1_asset_ret, alpha=0.8, c="magenta")
    for ticker in pf1_returns.columns:
        plt.annotate(ticker, (pf1_asset_vol[ticker], pf1_asset_ret[ticker]),xytext=(5,5),
        textcoords="offset points", fontsize=9,)
     # Assets on graph - portfolio 2
    plt.scatter(pf2_asset_vol, pf2_asset_ret, alpha=0.8, c="green")
    for ticker in pf2_returns.columns:
        plt.annotate(ticker, (pf2_asset_vol[ticker], pf2_asset_ret[ticker]),xytext=(5,5),
        textcoords="offset points", fontsize=9,)
               
    
    plt.xlabel("Monthly Volatility")
    plt.ylabel("Monthly Expected Return")
    plt.title(title)
    plt.legend()
    plt.tight_layout()
    plt.show()


def build_frontier(returns_df: pd.DataFrame, n_points: int = 40):
    gmvp = compute_gmvp(returns_df)
    mu = gmvp["mu"]
    S = gmvp["S"]

    # choose a feasible target-return range
    target_returns = np.linspace(mu.min(), mu.max(), n_points)

    frontier_risks = []
    frontier_returns = []

    for target in target_returns:
        try:
            ef = EfficientFrontier(mu, S, weight_bounds=(-1, 1))
            ef.efficient_return(target_return=target)

            exp_ret, vol, _ = ef.portfolio_performance()
            frontier_returns.append(exp_ret)
            frontier_risks.append(vol)

        except Exception:
            # some target returns may be infeasible
            continue

    return frontier_risks, frontier_returns, gmvp


def main():
    gold_stocks, pf_1_list, pf_2_list = load_split_gold(df_rand_path)         
    print(f"The first list is {pf_1_list}\n and the second is {pf_2_list}")
    pf1_open, pf1_close, pf2_open, pf2_close = load_work(price_path, pf_1_list, pf_2_list) 
    
    pf1_returns_M = data_engineer(pf1_close, pf1_open, method = "close_to_close")

    pf2_returns_M = data_engineer(pf2_close, pf2_open, method = "close_to_close") 
    pf1_returns_M2 = data_engineer(pf1_close, pf1_open, method = "open_to_close")

    pf2_returns_M2 = data_engineer(pf2_close, pf2_open, method = "open_to_close") 
    print(pf1_returns_M2.head())
    print(pf1_returns_M.head())
    pf1_gmvp = compute_gmvp(pf1_returns_M)
    pf2_gmvp = compute_gmvp(pf2_returns_M)

    print("\nPortfolio 1 GMVP weights:")
    for ticker, weight in pf1_gmvp["weights"].items():
        print(f"{ticker}: {weight:.4f}")

    print("\nPortfolio 2 GMVP weights:")
    for ticker, weight in pf2_gmvp["weights"].items():
        print(f"{ticker}: {weight:.4f}")
   
    plot_frontiers(pf1_returns_M, pf2_returns_M, title="Close-to-Close Portfolio 1 vs. Portfolio 2")
    
    plot_frontiers(pf1_returns_M2, pf2_returns_M2, title="Open-to-Close Portfolio 1 vs. Portfolio 2")

    return None

if __name__ == "__main__":
    main()




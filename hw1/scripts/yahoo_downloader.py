import pandas as pd
from pathlib import Path
import yfinance as yf

BASE_DIR = Path(__file__).resolve().parent.parent
df_download_path = BASE_DIR / "data" / "assigned_stocks.csv"
ticker_path = BASE_DIR / "data"  
tickers = pd.read_csv(df_download_path)



def main():
    
    list_tickers = tickers["x"].tolist()
    data = yf.download(list_tickers, start="2010-01-01", end="2026-02-28")
    data.to_csv(f"{ticker_path}/tickers.csv")
       
        
if __name__ == "__main__":
    main()

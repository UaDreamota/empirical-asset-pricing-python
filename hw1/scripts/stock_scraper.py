import re
import time 
import json
from pathlib import Path

from io import StringIO
from playwright.sync_api import sync_playwright
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

import pandas as pd

# Default path
BASE_DIR = Path(__file__).resolve().parent.parent
NAVIGATION_TIMEOUT_MS = 45000
SELECTOR_TIMEOUT_MS = 20000
MAX_NAVIGATION_RETRIES = 3
COOKIE_BUTTON_SELECTORS = [
    "button:has-text('Accept')",
    "button:has-text('Accept All')",
    "button:has-text('I Agree')",
    "button:has-text('AGREE')",
    "button:has-text('Got it')",
    "button:has-text('Consent')",
]

# I need to define the client
class PlaywrightClient:
    def __init__(self, headless: bool = False):
        self.headless = headless 
        print(f"[init] Starting Playwright client (headless={self.headless})", flush=True)
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=self.headless)
        self.context = None
        self.page = None
        self._create_page()
        print("[init] Playwright client ready", flush=True)

    def _create_page(self):
        if self.context is not None:
            self.context.close()

        self.context = self.browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/135.0.0.0 Safari/537.36"
            )
        )
        self.page = self.context.new_page()
        self.page.set_default_navigation_timeout(NAVIGATION_TIMEOUT_MS)
        self.page.set_default_timeout(SELECTOR_TIMEOUT_MS)

    def _goto_with_retry(self, url: str, label: str):
        last_error = None

        for attempt in range(1, MAX_NAVIGATION_RETRIES + 1):
            try:
                print(
                    f"[{label}] Opening {url} "
                    f"(attempt {attempt}/{MAX_NAVIGATION_RETRIES})",
                    flush=True,
                )
                self.page.goto(url, wait_until="domcontentloaded")
                return
            except PlaywrightTimeoutError as exc:
                last_error = exc
                print(f"[{label}] Navigation timed out: {exc}", flush=True)

                if attempt == MAX_NAVIGATION_RETRIES:
                    break

                self._create_page()
                backoff_seconds = 5 * attempt
                print(
                    f"[{label}] Retrying after {backoff_seconds} seconds",
                    flush=True,
                )
                time.sleep(backoff_seconds)

        raise RuntimeError(f"Could not open {url} after {MAX_NAVIGATION_RETRIES} attempts") from last_error

    def _dismiss_cookie_banner(self, label: str):
        for frame in self.page.frames:
            for selector in COOKIE_BUTTON_SELECTORS:
                button = frame.locator(selector).first
                try:
                    if button.count() == 0:
                        continue

                    button.click(timeout=2000)
                    print(f"[{label}] Clicked consent button: {selector}", flush=True)
                    self.page.wait_for_timeout(1000)
                    return True
                except Exception:
                    continue

        return False

    def _get_ptbv_table_html(self, ticker: str, url: str):
        label = f"ptbv:{ticker}"
        last_error = None

        for attempt in range(1, MAX_NAVIGATION_RETRIES + 1):
            if attempt > 1:
                self._create_page()

            self._goto_with_retry(url, label)
            self._dismiss_cookie_banner(label)

            try:
                print(
                    f"[{label}] Waiting for table "
                    f"(attempt {attempt}/{MAX_NAVIGATION_RETRIES})",
                    flush=True,
                )
                self.page.wait_for_selector("#style-1 table")
                return self.page.locator("#style-1 table").evaluate("el => el.outerHTML")
            except PlaywrightTimeoutError as exc:
                last_error = exc
                print(f"[{label}] Table did not appear: {exc}", flush=True)

                if self._dismiss_cookie_banner(label):
                    try:
                        self.page.wait_for_selector("#style-1 table", timeout=5000)
                        return self.page.locator("#style-1 table").evaluate("el => el.outerHTML")
                    except PlaywrightTimeoutError:
                        pass

                if attempt == MAX_NAVIGATION_RETRIES:
                    break

                backoff_seconds = 5 * attempt
                print(
                    f"[{label}] Retrying after {backoff_seconds} seconds",
                    flush=True,
                )
                time.sleep(backoff_seconds)

        raise RuntimeError(
            f"Could not load PTBV table for {ticker} after {MAX_NAVIGATION_RETRIES} attempts"
        ) from last_error

    def close(self):
        print("[close] Closing browser resources", flush=True)
        if self.context is not None:
            self.context.close()
        self.browser.close()
        self.playwright.stop()
        print("[close] Browser resources closed", flush=True)

    def get_ptbv(self, ticker: str):
        url = f"https://www.macrotrends.net/stocks/charts/{ticker}/{ticker}/price-book"
        table_html = self._get_ptbv_table_html(ticker, url)

        df = pd.read_html(StringIO(table_html), header=1)[0]

        df.columns = [str(col).strip() for col in df.columns]
        df["ticker"] = ticker
        print(f"[ptbv:{ticker}] Parsed {len(df)} rows", flush=True)
        time.sleep(10)
        print(f"[ptbv:{ticker}] Finished", flush=True)

        return df

    def get_marketcap(self, ticker: str):

        url = f"https://www.macrotrends.net/assets/php/market_cap.php?t={ticker}"
        self._goto_with_retry(url, f"mcap:{ticker}")
        self.page.wait_for_timeout(3000)

        html = self.page.content()

        match = re.search(r"var chartData\s*=\s*(\[[\s\S]*?\]);", html)
        if match is None:
            raise ValueError(f"Could not find chartData for {ticker}")

        data = json.loads(match.group(1))
        df = pd.DataFrame(data)

        df = df.rename(columns={"v1": "market_cap"})
        df["ticker"] = ticker
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df["market_cap"] = pd.to_numeric(df["market_cap"], errors="coerce")
        print(f"[mcap:{ticker}] Parsed {len(df)} rows", flush=True)

        time.sleep(3)
        print(f"[mcap:{ticker}] Finished", flush=True)

        return df

# I need to import my tickers
df_download_path = BASE_DIR / "data" / "assigned_stocks.csv"
df_rand_path = BASE_DIR / "data" / "assigned_random_stocks.csv"
out_path = BASE_DIR / "data" 
tickers = pd.read_csv(df_download_path)
rand = pd.read_csv(df_rand_path)
#stocks = pd.read_csv(f"{BASE_DIR}/data/tickers.csv")

def _has_output(path: Path):
    return path.exists() and path.stat().st_size > 0

def _get_output_paths(ticker: str):
    return out_path / f"{ticker}_ptbv.csv", out_path / f"{ticker}_mcap.csv"

def main():
    main_tickers = tickers["x"].tolist()
    print(f"[main] Loaded {len(main_tickers)} tickers", flush=True)

    pending = []
    completed = []

    for ticker in main_tickers:
        ptbv_path, mcap_path = _get_output_paths(ticker)
        needs_ptbv = not _has_output(ptbv_path)
        needs_mcap = not _has_output(mcap_path)

        if not needs_ptbv and not needs_mcap:
            completed.append(ticker)
            continue

        pending.append((ticker, needs_ptbv, needs_mcap))

    print(f"[main] Skipping {len(completed)} completed tickers", flush=True)
    print(f"[main] Need to process {len(pending)} tickers", flush=True)

    if not pending:
        print("[main] Nothing to do", flush=True)
        return None

    scraper = PlaywrightClient()
    failed = []
    try:
        for i, (ticker, needs_ptbv, needs_mcap) in enumerate(pending, start=1):
            print(f"[main] Processing {ticker} ({i}/{len(pending)})", flush=True)

            try:
                ptbv_path, mcap_path = _get_output_paths(ticker)

                if needs_ptbv:
                    df1 = scraper.get_ptbv(ticker)
                    df1.to_csv(ptbv_path)
                    print(f"[main] Wrote PTBV data to {ptbv_path}", flush=True)
                else:
                    print(f"[main] PTBV already present for {ticker}, skipping", flush=True)

                if needs_ptbv and needs_mcap:
                    print(f"[main] Sleeping 40 seconds before market cap for {ticker}", flush=True)
                    time.sleep(40)

                if needs_mcap:
                    df2 = scraper.get_marketcap(ticker)
                    df2.to_csv(mcap_path)
                    print(f"[main] Wrote market cap data to {mcap_path}", flush=True)
                else:
                    print(f"[main] Market cap already present for {ticker}, skipping", flush=True)

                print(f"[main] Sleeping 40 seconds before next ticker", flush=True)
                time.sleep(40)
            except Exception as exc:
                failed.append(ticker)
                print(f"[main] Failed for {ticker}: {exc}", flush=True)
    finally:
        scraper.close()

    if failed:
        print(f"[main] Failed tickers: {failed}", flush=True)

    return None

if __name__ == "__main__":
    main()

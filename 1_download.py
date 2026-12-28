"""
Step 1: Download daily prices from Yahoo Finance.

Reads:  universe.csv
Writes: prices.parquet (one row per ticker per day)
        runs/<date>/missing_tickers.csv
"""

import time
from pathlib import Path

import pandas as pd
import yfinance as yf

# Settings
HISTORY = "2y"
BATCH_SIZE = 100            # tickers per request
PAUSE_SECONDS = 1           # wait between requests, so Yahoo is less likely to block us
MAX_MISSING_PCT = 10        # stop if more than this % of tickers fail


def download_prices(tickers):
    """Download daily prices and return one row per ticker per day."""
    batches = []
    for i in range(0, len(tickers), BATCH_SIZE):
        batch = tickers[i : i + BATCH_SIZE]

        # auto_adjust=True adjusts all prices for splits and dividends
        data = yf.download(batch, period=HISTORY, auto_adjust=True, progress=False)

        # Yahoo returns a wide table, with a set of columns for every ticker:
        #     Date   | Close AAPL | Close MSFT | Volume AAPL | Volume MSFT
        # stack() makes it long, with one row per ticker per day:
        #     Date   | Ticker | Close | Volume
        batches.append(data.stack("Ticker", future_stack=True).reset_index())

        print(f"Downloaded {i + len(batch)} of {len(tickers)}")
        time.sleep(PAUSE_SECONDS)

    prices = pd.concat(batches)
    prices.columns = prices.columns.str.lower()
    return prices.dropna(subset="close")


tickers = pd.read_csv("universe.csv")["ticker"].drop_duplicates().tolist()
prices = download_prices(tickers)

# Yahoo sometimes drops tickers, so try the missing ones once more
missing = sorted(set(tickers) - set(prices["ticker"]))
if missing:
    print(f"Retrying {len(missing)} missing tickers")
    prices = pd.concat([prices, download_prices(missing)])
    missing = sorted(set(tickers) - set(prices["ticker"]))

# Don't replace good data with a bad download
missing_pct = len(missing) / len(tickers) * 100
if missing_pct > MAX_MISSING_PCT:
    raise SystemExit(f"Stopped: {missing_pct:.0f}% of tickers are missing. Nothing was saved.")

prices = prices.sort_values(["ticker", "date"])
prices.to_parquet("prices.parquet", index=False)

# Each run gets a folder named after the latest trading day
latest_date = prices["date"].max()
folder = Path("runs") / f"{latest_date:%Y-%m-%d}"
folder.mkdir(parents=True, exist_ok=True)
pd.DataFrame({"ticker": missing}).to_csv(folder / "missing_tickers.csv", index=False)

print(f"Saved prices for {prices['ticker'].nunique()} tickers up to {latest_date:%Y-%m-%d}")
print(f"Tickers still missing: {len(missing)}")

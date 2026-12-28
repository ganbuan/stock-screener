"""
Step 3: Find the stocks that pass every filter on the latest day.

Reads:  features.parquet, universe.csv
Writes: runs/<date>/watchlist.csv
"""

from pathlib import Path

import pandas as pd

# Filters
MIN_PRICE = 10
MIN_AVG_DOLLAR_VOLUME = 50_000_000
MIN_ADR_PCT = 3.5
MIN_RS_RATING = 85
MIN_PCT_ABOVE_LOW = 50      # at least 50% above the 52-week low
MAX_PCT_BELOW_HIGH = 25     # within 25% of the 52-week high

df = pd.read_parquet("features.parquet")
latest_date = df["date"].max()
today = df[df["date"] == latest_date]

# Each filter is a column of True/False values, one per stock.
# Stocks without enough history have blank values, which count as False.
uptrend = (
    (today["close"] > today["ema_50"])
    & (today["ema_50"] > today["ema_150"])
    & (today["ema_150"] > today["ema_200"])
    & (today["ema_200"] > today["ema_200_month_ago"])
)
far_from_low = today["pct_above_low"] >= MIN_PCT_ABOVE_LOW
near_high = today["pct_from_high"] >= -MAX_PCT_BELOW_HIGH
strong = today["rs_rating"] > MIN_RS_RATING
volatile = today["adr_pct"] > MIN_ADR_PCT
not_cheap = today["close"] > MIN_PRICE
liquid = today["avg_dollar_volume"] > MIN_AVG_DOLLAR_VOLUME

watchlist = today[
    uptrend & far_from_low & near_high & strong & volatile & not_cheap & liquid
]

# Add the sector and industry, then put the strongest stocks first
universe = pd.read_csv("universe.csv").drop_duplicates("ticker").fillna("Unknown")
watchlist = watchlist.merge(universe, on="ticker")
watchlist = watchlist.sort_values("rs_rating", ascending=False)

columns = [
    "ticker", "sector", "industry", "close", "rs_rating", "adr_pct",
    "avg_dollar_volume", "pct_above_low", "pct_from_high",
]
folder = Path("runs") / f"{latest_date:%Y-%m-%d}"
folder.mkdir(parents=True, exist_ok=True)
watchlist[columns].round(2).to_csv(folder / "watchlist.csv", index=False)

print(f"{latest_date:%Y-%m-%d}: {len(watchlist)} of {len(today)} stocks passed")

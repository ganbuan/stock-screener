"""
Step 2: Add features to the prices.

Reads:  prices.parquet
Writes: features.parquet (the same rows, with more columns)
"""

import pandas as pd

df = pd.read_parquet("prices.parquet")


def rolling_mean(column, days):
    """Average of the last N days, calculated separately for each ticker."""
    return df.groupby("ticker")[column].transform(lambda x: x.rolling(days).mean())


# Trend: exponential moving averages (EMAs)
for days in [10, 20, 50, 150, 200]:
    df[f"ema_{days}"] = df.groupby("ticker")["close"].transform(
        lambda x: x.ewm(span=days, adjust=False).mean()
    )

# The 200-day EMA one month (21 trading days) ago, to check that it is rising
df["ema_200_month_ago"] = df.groupby("ticker")["ema_200"].shift(21)

# Liquidity: how many shares and dollars trade per day
df["avg_volume"] = rolling_mean("volume", 50)
df["dollar_volume"] = df["close"] * df["volume"]
df["avg_dollar_volume"] = rolling_mean("dollar_volume", 50)

# Volatility: average daily range (ADR), as a percentage
df["daily_range_pct"] = (df["high"] / df["low"] - 1) * 100
df["adr_pct"] = rolling_mean("daily_range_pct", 20)

# 52-week range (252 trading days), using closing prices
close_by_ticker = df.groupby("ticker")["close"]
df["high_52w"] = close_by_ticker.transform(lambda x: x.rolling(252).max())
df["low_52w"] = close_by_ticker.transform(lambda x: x.rolling(252).min())
df["pct_from_high"] = (df["close"] / df["high_52w"] - 1) * 100
df["pct_above_low"] = (df["close"] / df["low_52w"] - 1) * 100

# Relative strength (RS): performance over 3, 6, 9 and 12 months,
# with the last 3 months counting double
df["rs_score"] = (
    0.4 * df["close"] / close_by_ticker.shift(63)
    + 0.2 * df["close"] / close_by_ticker.shift(126)
    + 0.2 * df["close"] / close_by_ticker.shift(189)
    + 0.2 * df["close"] / close_by_ticker.shift(252)
)

# Rank every stock against the others on the same day (99 = strongest)
df["rs_rating"] = df.groupby("date")["rs_score"].rank(pct=True) * 99

df.to_parquet("features.parquet", index=False)
print(f"Saved features for {df['ticker'].nunique()} tickers")

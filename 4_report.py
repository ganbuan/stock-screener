"""
Step 4: Draw a chart for every stock on the watchlist.

Reads:  features.parquet, runs/<date>/watchlist.csv
Writes: runs/<date>/charts.pdf
"""

from pathlib import Path

import matplotlib.pyplot as plt
import mplfinance as mpf
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages

# Settings
DAYS_TO_SHOW = 126          # trading days, about 6 months
EMA_COLOURS = {"ema_10": "blue", "ema_20": "orange", "ema_50": "purple"}


def draw_sector_chart(watchlist, pdf):
    """Add one page to the PDF: how many stocks are in each sector."""
    fig, ax = plt.subplots(figsize=(12, 8))
    counts = watchlist["sector"].value_counts().sort_values()
    bars = ax.barh(counts.index, counts)
    ax.bar_label(bars, padding=3)
    ax.set_title(f"Watchlist by sector ({len(watchlist)} stocks)")
    ax.set_xlabel("Number of stocks")
    fig.tight_layout()
    pdf.savefig(fig)
    plt.close(fig)


def draw_stock_chart(stock, history, pdf):
    """Add one page to the PDF: candles, EMAs and volume for one stock."""
    lines = [
        mpf.make_addplot(history[ema], color=colour, label=ema)
        for ema, colour in EMA_COLOURS.items()
    ]
    # Panel 1 is the volume panel, below the candles
    lines.append(mpf.make_addplot(history["avg_volume"], panel=1, color="grey"))

    title = (
        f"{stock['ticker']}  |  {stock['sector']}  |  RS {stock['rs_rating']:.0f}"
        f"  |  ADR {stock['adr_pct']:.1f}%  |  {stock['pct_from_high']:.0f}% from high"
    )
    fig, _ = mpf.plot(
        history, type="candle", style="yahoo", volume=True, addplot=lines,
        title={"title": title, "weight": "bold"}, figsize=(12, 8),
        returnfig=True,
    )
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


df = pd.read_parquet("features.parquet")
folder = Path("runs") / f"{df['date'].max():%Y-%m-%d}"
watchlist = pd.read_csv(folder / "watchlist.csv")

if watchlist.empty:
    raise SystemExit("No stocks passed, so there is nothing to chart.")

with PdfPages(folder / "charts.pdf") as pdf:
    draw_sector_chart(watchlist, pdf)
    for _, stock in watchlist.iterrows():
        history = df[df["ticker"] == stock["ticker"]].set_index("date").tail(DAYS_TO_SHOW)
        draw_stock_chart(stock, history, pdf)

print(f"Saved {len(watchlist)} stock charts to {folder / 'charts.pdf'}")

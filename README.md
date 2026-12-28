# Stock Screener

Four short Python scripts that screen US stocks for strong uptrends and chart the ones that pass.

## Problem

- **Too many stocks:** I can't look through thousands of charts every day. I only want to see the few that fit my criteria.
- **Too much code:** My first version grew to more than 30 files. I wanted four scripts that I can read from top to bottom.
- **Hard to review:** I wanted each day's watchlist and charts saved by date, so I can look back at them later.

## Workflow

1. **Download** 2 years of daily prices from Yahoo Finance.
2. **Analyse** the prices by adding features such as moving averages and relative strength.
3. **Screen** for the stocks that pass every filter.
4. **Report** the results as a PDF of daily candle charts.

### Prerequisites

- Python 3.11 or newer
- The packages in `requirements.txt`

### Run it

Get the code and create your stock list (you only do this once):

```bash
git clone https://github.com/ganbuan/stock-screener.git
cd stock-screener
pip install -r requirements.txt
cp universe_sample.csv universe.csv
```

Then run the scripts in order, after the US market has closed:

```bash
python 1_download.py
python 2_analyse.py
python 3_screen.py
python 4_report.py
```

If you change a filter, you only need to rerun steps 3 and 4.

### universe.csv format

This is the list of stocks to screen.

| Column | Example | Notes |
|---|---|---|
| `ticker` | `NVDA` | Yahoo's format, so `BRK-B` and not `BRK.B` |
| `sector` | `Technology` | Can be left blank |
| `industry` | `Semiconductors` | Can be left blank |

The sample has 25 stocks, which is enough to try the scripts but too few for real use. The RS rating ranks each stock against the others in your list, so a longer list gives a more useful rating.

### Settings

The filters are at the top of `3_screen.py`. A stock must pass all of them.

| Setting | Default | Meaning |
|---|---|---|
| `MIN_PRICE` | `10` | Price is above $10 |
| `MIN_AVG_DOLLAR_VOLUME` | `50_000_000` | More than $50M traded per day, on average |
| `MIN_ADR_PCT` | `3.5` | Moves more than 3.5% per day, on average |
| `MIN_RS_RATING` | `85` | RS rating is above 85 |
| `MIN_PCT_ABOVE_LOW` | `50` | At least 50% above the 52-week low |
| `MAX_PCT_BELOW_HIGH` | `25` | Within 25% of the 52-week high |

The stock must also be in an uptrend: price > EMA 50 > EMA 150 > EMA 200, with the EMA 200 higher than it was a month ago. The uptrend and 52-week rules are based on Mark Minervini's Trend Template.

## Sample output

These examples use made-up stocks and prices.

In the terminal, after step 3:

```
2026-12-28: 22 of 300 stocks passed
```

The first rows of `watchlist.csv`, strongest first (some columns left out):

| ticker | sector | close | rs_rating | adr_pct | pct_above_low | pct_from_high |
|---|---|---|---|---|---|---|
| DEMO297 | Healthcare | 44.35 | 99.0 | 5.57 | 246.49 | 0.0 |
| DEMO225 | Financial Services | 132.74 | 98.67 | 3.54 | 186.22 | 0.0 |
| DEMO123 | Energy | 114.64 | 98.34 | 4.29 | 196.9 | -4.42 |
| DEMO283 | Energy | 92.6 | 98.01 | 5.42 | 183.72 | -4.72 |

## How it's calculated

- **EMA:** exponential moving average of the closing price, which gives recent days more weight.
- **Average dollar volume:** close × volume, averaged over 50 days.
- **ADR%:** average daily range. It is (high / low − 1) × 100, averaged over 20 days.
- **52-week high and low:** the highest and lowest closing prices of the last 252 trading days.
- **RS rating:** each stock's performance over the last 3, 6, 9 and 12 months, with the last 3 months counting double. Stocks are then ranked against each other, where 99 is the strongest. This is my approximation of IBD's RS Rating, not the official number.

All prices are adjusted for splits and dividends.

## Project Structure

```
stock-screener/
├── 1_download.py
├── 2_analyse.py
├── 3_screen.py
├── 4_report.py
├── universe_sample.csv
├── requirements.txt
├── LICENSE
├── README.md
├── .gitignore
│
├── universe.csv            (your stock list)
├── prices.parquet          (made by step 1)
├── features.parquet        (made by step 2)
└── runs/
    └── 2026-12-28/         (one folder per US trading day)
        ├── watchlist.csv
        ├── charts.pdf
        └── missing_tickers.csv
```

Everything below the gap stays on your computer and is ignored by Git.

## Current Limitations

- Recent IPOs never appear, because the filters need about a year of prices.
- If you run it while the US market is open, the last day will be incomplete.
- It relies on [yfinance](https://github.com/ranaroussi/yfinance), an unofficial tool, so downloads can fail or be blocked. If too many fail, step 1 stops and keeps your old prices.

## Contact

For anything related to this project, you can reach me on [LinkedIn](https://www.linkedin.com/in/ganbuan/).

---

*For education and research only. This is not financial advice.*

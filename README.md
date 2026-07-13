# Empirical Asset Pricing in Python

Coursework implementations of portfolio construction and empirical asset-pricing methods, using a sample of S&P 500 stocks from January 2010 through February 2026.

The repository highlights an end-to-end research workflow: collecting and cleaning market data, constructing portfolios, estimating factor-adjusted performance, running cross-sectional regressions, and checking whether the conclusions survive alternative measurement windows.

## What is included

### Homework 1 — data collection and portfolio construction

- Download adjusted stock prices from Yahoo Finance.
- Collect historical market capitalization and price-to-book data with Playwright.
- Construct equal-, price-, and capitalization-weighted indices.
- Estimate global minimum-variance portfolios and efficient frontiers.

### Homework 3 — empirical asset pricing

- Engineer monthly size, short-term reversal, momentum, and skewness characteristics.
- Form independently sorted 3×3 portfolios with equal and lagged-value weights.
- Estimate Fama–French–Carhart–Pástor–Stambaugh alphas with Newey–West standard errors.
- Run monthly Fama–MacBeth cross-sectional regressions.
- Test alternative reversal and skewness horizons as robustness checks.

The main sample suggests a strong negative size effect, weaker evidence of short-term reversal, and no robust skewness effect. Selected generated tables are retained in [`hw3/outputs`](hw3/outputs); the full methodology and discussion are in [`hw3/write_up.typ`](hw3/write_up.typ).

## Repository structure

```text
.
├── hw1/
│   ├── scripts/          # Data acquisition, indices, and Markowitz analysis
│   └── data/README.md    # Required input-data layout
├── hw3/
│   ├── scripts/          # Portfolio sorts, alphas, Fama–MacBeth, robustness
│   ├── outputs/          # Selected reproducible result tables
│   ├── data/README.md    # Required input-data layout
│   └── write_up.typ      # Research report source (Typst)
└── requirements.txt
```

## Setup

Python 3.10 or newer is required.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
playwright install chromium
```

Raw market data and course allocation files are not committed because of their size, provenance, and personal identifiers. See the README inside each data directory for the expected files. Once the inputs are present, run scripts from the repository root:

```bash
python hw1/scripts/markowitz.py
python hw3/scripts/final_portfolio_analysis.py
python hw3/scripts/fm_reg.py
python hw3/scripts/robustness_checks.py
```

The analysis scripts resolve paths relative to their homework directory, so no machine-specific paths are required.

## Notes

- This is academic research code and is not investment advice.
- The Homework 3 report is joint coursework; contributor attribution is retained in the report.
- External datasets remain subject to their original providers' terms.


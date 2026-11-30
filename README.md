# Value at Risk (VaR) and Expected Shortfall (ES) Estimation

## Overview

This project is being developed for BUS 367 (Python for Finance) at Stony Brook University.

The goal of this project is to investigate different methods of estimating financial risk using historical market data. In particular, we want to study Value at Risk (VaR) and Expected Shortfall (ES), compare historical and parametric estimates, and understand the limitations of the assumptions that go into these models.

## Research Objectives

- Estimate VaR and Expected Shortfall for individual securities in the S&P 500.
- Compare historical estimates with estimates obtained under the assumption that returns are normally distributed.
- Investigate how these risk measures differ across securities.
- Examine the effect of diversification on portfolio risk.
- Understand the mathematical reasoning behind each estimation method and its limitations.

## Data Collection

For the cross-sectional portion of this project, we are using one year of daily historical market data for the current constituents of the S&P 500.

The data collection process consists of the following steps:

1. Extract the current S&P 500 constituent list from Wikipedia using pandas.
2. Standardize the ticker symbols so that they can be recognized by Yahoo Finance.
3. Download historical market data using yfinance.
4. Adjust prices for dividends and stock splits.
5. Store the complete dataset in the raw data directory.
6. Extract the adjusted closing prices and store them separately for further analysis.

At the time of the initial extraction, the S&P 500 contained 503 securities representing 500 companies.

Both datasets are saved with the date of extraction in their filenames since the constituents and historical data may change between extractions.

## Methodology

### Data Preprocessing

Before estimating risk, we will investigate missing observations and determine how they should be handled. We will then use adjusted closing prices to calculate daily percentage returns for each security.

### Historical Estimation

We will estimate VaR using the empirical distribution of historical returns and Expected Shortfall using the corresponding lower tail of that distribution.

This method does not require us to assume that returns follow a particular probability distribution.

### Parametric Estimation

We will also estimate VaR and Expected Shortfall under the assumption that daily returns follow a normal distribution.

By comparing these estimates with those obtained using the historical method, we can investigate how the assumption of normality affects our estimation of risk.

### Portfolio Analysis

After estimating risk for individual securities, we intend to examine how combining securities into a portfolio affects VaR and Expected Shortfall.

### Time-Series Analysis

A complementary portion of the project examines historical and Gaussian risk estimates for SPY, QQQ, and a portfolio consisting of both ETFs. This portion investigates how risk estimates change over time and how accurately they predict realized losses.

## Repository Structure

```text
.
├── data/
│   ├── raw/
│   └── processed/
├── src/
│   ├── data.py
│   ├── risk.py
│   ├── portfolio.py
│   └── backtesting.py
├── notebooks/
├── figures/
├── results/
├── report/
├── presentation/
├── requirements.txt
└── README.md
```

## Installation

Create and activate a Python virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

To download and process the S&P 500 market data, run the following command from the root of the repository:

```bash
python src/data.py
```

## Current Progress

- [x] Establish repository structure
- [x] Extract S&P 500 constituents
- [x] Standardize ticker symbols
- [x] Download historical market data
- [x] Preserve raw market data
- [x] Extract adjusted closing prices
- [ ] Validate data and investigate missing observations
- [ ] Calculate daily returns
- [ ] Develop mathematical definitions and derivations
- [ ] Implement historical VaR and ES estimators
- [ ] Implement Gaussian VaR and ES estimators
- [ ] Compare risk estimates
- [ ] Conduct portfolio analysis
- [ ] Integrate time-series and backtesting analysis
- [ ] Complete Jupyter notebook
- [ ] Complete report and presentation

## Limitations

The cross-sectional analysis uses the current constituents of the S&P 500 rather than the historical constituents at each observation date. This may introduce survivorship bias.

Additionally, estimating extreme quantiles using only one year of daily observations may introduce considerable estimation uncertainty, particularly at higher confidence levels.

## References

### Data and Implementation

- [List of S&P 500 Companies](https://en.wikipedia.org/wiki/List_of_S%26P_500_companies)
- [Yahoo Finance](https://finance.yahoo.com/)
- [yfinance Documentation](https://ranaroussi.github.io/yfinance/)
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [NumPy Documentation](https://numpy.org/doc/)
- [SciPy Documentation](https://docs.scipy.org/doc/scipy/)

### Mathematical and Theoretical References

- [Value at Risk](https://en.wikipedia.org/wiki/Value_at_risk)
- [Expected Shortfall](https://en.wikipedia.org/wiki/Expected_shortfall)
- [Quantile Function](https://en.wikipedia.org/wiki/Quantile_function)
- [Empirical Distribution Function](https://en.wikipedia.org/wiki/Empirical_distribution_function)
- [Coherent Measures of Risk — Artzner et al. (1999)](https://doi.org/10.1111/1467-9965.00068)
- [On the Coherence of Expected Shortfall — Acerbi and Tasche (2002)](https://arxiv.org/abs/cond-mat/0104295)

## Project Status

This project is currently under development. The methodology, references, and results will be updated as the research progresses.

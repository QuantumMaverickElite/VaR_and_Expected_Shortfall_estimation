# Value at Risk (VaR) and Expected Shortfall (ES) Estimation

## Overview

This project was developed for BUS 367 (Python for Finance) at Stony Brook University.

What we wanted to investigate was how different methods of estimating financial risk compare to one another. In particular, we wanted to see how reasonable the assumption of normally distributed returns is when we are trying to estimate extreme losses. We also wanted to investigate how diversification affects these estimates.

The project consists of two parts:

- A cross-sectional analysis of individual securities in the S&P 500 and equally weighted portfolios of different sizes.
- A time-series analysis of SPY, QQQ and a 50/50 portfolio using rolling risk estimates and backtesting.

## Data Collection and Preprocessing

For the cross-sectional analysis, we extracted one year of daily market data for all 503 securities that were in the S&P 500 at the time of extraction.

The data was extracted on November 30, 2026, and covers trading days from November 28, 2025 through November 27, 2026.

We found that four securities had missing observations:

| Ticker | Missing Observations |
| ------ | -------------------: |
| FDXF   |                  122 |
| HONA   |                  135 |
| SNDK   |                    5 |
| VYLR   |                  210 |

We initially considered interpolation for SNDK because it was only missing five observations. After investigating the data, we found that all five missing observations were at the end of the dataset. Because of this, we would have had to extrapolate rather than interpolate. We decided against introducing artificial observations into our analysis.

After removing these four securities, we were left with 251 trading days and 499 securities. From this data we calculated 250 daily returns for each security.

## Methodology

We calculated historical and Gaussian VaR and Expected Shortfall at the 95% and 99% confidence levels.

For the historical estimates, we used the empirical distribution of the returns. For the Gaussian estimates, we assumed that returns follow a normal distribution with the mean and standard deviation estimated from the data.

We also calculated skewness and excess kurtosis because we wanted to understand why the two methods might produce different results.

For our diversification analysis, we constructed equally weighted portfolios of different sizes. For each portfolio size, we randomly selected securities without replacement 100 times and calculated the average of the resulting risk estimates.

The mathematical definitions, derivations and reasoning behind these decisions are explained in the mathematical framework document in the `math/` directory.

## Main Results

### Individual Securities

The following values represent the average risk estimates across the 499 securities.

| Risk Measure | Historical | Gaussian | Historical More Severe |
| ------------ | ---------: | -------: | ---------------------: |
| 95% VaR      |    -3.406% |  -3.707% |                 22.85% |
| 95% ES       |    -4.876% |  -4.667% |                 68.94% |
| 99% VaR      |    -5.698% |  -5.272% |                 67.54% |
| 99% ES       |    -7.564% |  -6.051% |                 80.36% |

What we found interesting was that the Gaussian model did not always give us less severe estimates of risk. At the 95% confidence level, Gaussian VaR was generally more conservative. However, when we looked further into the tail of the distribution, historical Expected Shortfall generally gave us more severe estimates.

We also found that 493 out of 499 securities had positive excess kurtosis.

### Equal Weight Portfolio

| Risk Measure | Historical | Gaussian |
| ------------ | ---------: | -------: |
| 95% VaR      |   -1.3117% | -1.2550% |
| 95% ES       |   -1.6856% | -1.5918% |
| 99% VaR      |   -1.7690% | -1.8043% |
| 99% ES       |   -2.4806% | -2.0774% |

An interesting observation here is that the two methods gave us relatively similar estimates of 99% VaR, but there was a much larger difference between the Expected Shortfall estimates.

### Diversification

| Number of Securities | Average Daily Volatility |
| -------------------: | -----------------------: |
|                    1 |                  2.4796% |
|                    2 |                  1.8045% |
|                    5 |                  1.2918% |
|                   10 |                  1.0886% |
|                   20 |                  0.9384% |
|                   50 |                  0.8664% |
|                  100 |                  0.8356% |
|                  200 |                  0.8144% |
|                  499 |                  0.8060% |

We found that increasing the number of securities in our portfolio reduced all of our estimated risk measures. However, the marginal benefit of adding more securities decreased as the portfolio got larger.

## Repository Structure

```text
data/
    raw/           Original downloaded market data
    processed/     Adjusted closing prices
    cleaned/       Closing prices without missing observations
    returns/       Daily percentage returns

src/
    data.py
    preprocessing.py
    returns.py
    risk.py
    portfolio.py
    visualization.py
    backtesting.py

results/           Numerical results from the analysis
figures/           Individual graphs
math/              Mathematical framework and LaTeX source
report/            Figures and tables document and written report
presentation/      Presentation materials
```

## Reproducing the Results

Create a virtual environment and install the dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The following scripts should be executed from the root of the repository:

```bash
python src/preprocessing.py
python src/returns.py
python src/risk.py
python src/portfolio.py
python src/visualization.py
```

The original data extraction script can be executed using:

```bash
python src/data.py
```

However, this will download a new dataset. If the goal is to reproduce the results reported here, use the existing November 30, 2026 dataset instead. The analysis scripts automatically select the most recent dataset in their respective directories, so make sure that the intended snapshot is selected.

## Documentation

- `math/`: Mathematical definitions, derivations, assumptions and limitations of the models.
- `report/figures_and_tables.pdf`: Combined figures and tables from both portions of the project.
- `src/`: Python scripts containing explanations and references throughout the code.
- `results/`: Numerical results that can be used in the written report and presentation.

## Limitations

Our cross-sectional analysis uses the constituents of the S&P 500 at the time of extraction rather than the constituents at each historical observation date. This may introduce selection and survivorship bias.

Another issue is that we only have 250 daily returns for each security. At the 99% confidence level, our historical Expected Shortfall is based on the equivalent of only 2.5 observations.

The cross-sectional results compare historical and Gaussian estimates using the same sample. They do not establish which method is more accurate at predicting future losses. The time-series backtesting portion of the project addresses that question separately.

For the cross-sectional analysis, we use negative returns to represent losses. The time-series analysis uses the positive-loss convention. These conventions are mathematically equivalent when the signs are handled consistently.

## References

- [List of S&P 500 Companies](https://en.wikipedia.org/wiki/List_of_S%26P_500_companies)
- [Yahoo Finance](https://finance.yahoo.com/)
- [yfinance Documentation](https://ranaroussi.github.io/yfinance/)
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [NumPy Documentation](https://numpy.org/doc/stable/)
- [SciPy Documentation](https://docs.scipy.org/doc/scipy/)
- [Value at Risk](https://en.wikipedia.org/wiki/Value_at_risk)
- [Expected Shortfall](https://en.wikipedia.org/wiki/Expected_shortfall)
- [Empirical Distribution Function](https://en.wikipedia.org/wiki/Empirical_distribution_function)
- [Coherent Measures of Risk](https://doi.org/10.1111/1467-9965.00068)
- [On the Coherence of Expected Shortfall](https://arxiv.org/abs/cond-mat/0104295)

Additional references are provided in the Python scripts and mathematical framework document.

## Remaining Deliverables

- [x] Data acquisition and preprocessing
- [x] Daily return calculations
- [x] Historical and Gaussian risk estimation
- [x] Portfolio and diversification analysis
- [x] Mathematical framework
- [x] Figures and tables
- [ ] Final consolidated Jupyter notebook
- [ ] Final written report
- [ ] Presentation
- [ ] Final submission

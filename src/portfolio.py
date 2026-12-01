import pandas as pd
import pathlib
import numpy as np
from risk import historical_var, historical_es, gaussian_var, gaussian_es

# What I want to do here is see how the VaR and Expected Shortfall change
# when we combine the individual stocks into a portfolio. I also want to
# see what happens to our risk as we increase the number of stocks that
# we have in our portfolio.

directory = pathlib.Path("data/returns")
files = list(directory.glob("*.csv"))
newest_file = max(files)
returns = pd.read_csv(newest_file, parse_dates=True, index_col=0)

# First I'm going to construct an equally weighted portfolio of all the
# stocks that we have. Because each stock has the same weight, we can
# calculate the return of the portfolio by taking the mean of the returns
# of all the stocks for each trading day.
# This assumes that we rebalance our portfolio every day.
# References:
# https://en.wikipedia.org/wiki/Modern_portfolio_theory
# https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.mean.html
portfolio_returns = returns.mean(axis=1)

# Now I want to use the same methods that we used in risk.py to calculate
# the risk of our portfolio. That way our methodology is consistent
# between the individual stocks and the portfolio.
confidence_levels = [0.95, 0.99]

portfolio_risk = pd.DataFrame(index=["Equal_Weight"])

portfolio_risk["Mean"] = portfolio_returns.mean()
portfolio_risk["Standard_Deviation"] = portfolio_returns.std()
portfolio_risk["Skewness"] = portfolio_returns.skew()
portfolio_risk["Excess_Kurtosis"] = portfolio_returns.kurt()

for confidence in confidence_levels:
    level = int(confidence * 100)

    portfolio_risk[f"Historical_VaR_{level}"] = historical_var(
        portfolio_returns, confidence
    )

    portfolio_risk[f"Historical_ES_{level}"] = historical_es(
        portfolio_returns, confidence
    )

    portfolio_risk[f"Gaussian_VaR_{level}"] = gaussian_var(
        portfolio_returns, confidence
    )

    portfolio_risk[f"Gaussian_ES_{level}"] = gaussian_es(portfolio_returns, confidence)

print(portfolio_risk.T)

# Now I want to investigate what happens when we increase the number of
# stocks that we have in a portfolio. The issue is that if I just select
# the first n stocks, my results might be dependent on which stocks I
# selected. To avoid this I'm going to randomly select stocks multiple
# times for each portfolio size and take the average of the risk estimates.
# References:
# https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.choice.html
# https://numpy.org/doc/stable/reference/random/generator.html

rng = np.random.default_rng(42)

portfolio_sizes = [1, 2, 5, 10, 20, 50, 100, 200, len(returns.columns)]
number_of_trials = 100

diversification_results = []

for size in portfolio_sizes:
    for trial in range(number_of_trials):

        selected_stocks = rng.choice(returns.columns, size=size, replace=False)

        selected_returns = returns[selected_stocks].mean(axis=1)

        diversification_results.append(
            {
                "Portfolio_Size": size,
                "Trial": trial,
                "Standard_Deviation": selected_returns.std(),
                "Historical_VaR_95": historical_var(selected_returns, 0.95),
                "Historical_ES_95": historical_es(selected_returns, 0.95),
                "Gaussian_VaR_95": gaussian_var(selected_returns, 0.95),
                "Gaussian_ES_95": gaussian_es(selected_returns, 0.95),
                "Historical_VaR_99": historical_var(selected_returns, 0.99),
                "Historical_ES_99": historical_es(selected_returns, 0.99),
                "Gaussian_VaR_99": gaussian_var(selected_returns, 0.99),
                "Gaussian_ES_99": gaussian_es(selected_returns, 0.99),
            }
        )

# Now that I have the results for each of the trials I'm going to group
# the results by portfolio size and take their means.
# References:
# https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html

diversification_results = pd.DataFrame(diversification_results)

average_diversification = (
    diversification_results.drop(columns=["Trial"]).groupby("Portfolio_Size").mean()
)

print(average_diversification)

# Finally I'm going to save the results so that we can use them later
# when we make the graphs for our presentation.

p = pathlib.Path("results")

portfolio_risk.to_csv(p / f"portfolio_risk_{newest_file.name}")

portfolio_returns.to_csv(p / f"portfolio_returns_{newest_file.name}")

diversification_results.to_csv(
    p / f"diversification_trials_{newest_file.name}", index=False
)

average_diversification.to_csv(p / f"diversification_average_{newest_file.name}")

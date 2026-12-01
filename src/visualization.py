import pandas as pd
import pathlib
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm

# What I want to do here is visualize the results that we got from
# risk.py and portfolio.py. I want to see how different our historical
# and Gaussian estimates are and how much diversification affects
# the risk of our portfolio.

directory = pathlib.Path("data/returns")
files = list(directory.glob("*.csv"))
newest_file = max(files)

results_directory = pathlib.Path("results")
figures_directory = pathlib.Path("figures")
figures_directory.mkdir(parents=True, exist_ok=True)

risk_estimates = pd.read_csv(
    results_directory / f"risk_{newest_file.name}", index_col=0
)

portfolio_risk = pd.read_csv(
    results_directory / f"portfolio_risk_{newest_file.name}", index_col=0
)

portfolio_returns = pd.read_csv(
    results_directory / f"portfolio_returns_{newest_file.name}",
    parse_dates=True,
    index_col=0,
).iloc[:, 0]

diversification = pd.read_csv(
    results_directory / f"diversification_average_{newest_file.name}", index_col=0
)

# I'm going to use percentages in the graphs rather than decimals
# because it will be easier to interpret the results during the
# presentation. The actual results in our CSV files are still decimals.

# First I want to compare the distribution of our portfolio returns
# to a normal distribution with the same mean and standard deviation.
# The idea is to see how reasonable our assumption of normality is.
# References:
# https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.hist.html
# https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.norm.html

mean = portfolio_returns.mean() * 100
std = portfolio_returns.std() * 100

x = np.linspace(portfolio_returns.min() * 100, portfolio_returns.max() * 100, 500)

plt.figure(figsize=(10, 6))

plt.hist(
    portfolio_returns * 100,
    bins=30,
    density=True,
    alpha=0.6,
    label="Historical Returns",
)

plt.plot(x, norm.pdf(x, loc=mean, scale=std), label="Normal Distribution")

plt.xlabel("Daily Return (%)")
plt.ylabel("Probability Density")
plt.title("Distribution of Equal Weight Portfolio Returns")
plt.legend()
plt.tight_layout()
plt.savefig(figures_directory / "portfolio_distribution.pdf")
plt.close()


# Now I want to look at where our VaR and Expected Shortfall estimates
# fall on the actual distribution. I'm using the 99% confidence level
# because the differences between the estimators are more interesting
# when we are looking at the extreme values.
# Reference:
# https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.axvline.html

plt.figure(figsize=(10, 6))

plt.hist(
    portfolio_returns * 100,
    bins=30,
    density=True,
    alpha=0.5,
    label="Historical Returns",
)

plt.plot(x, norm.pdf(x, loc=mean, scale=std), label="Normal Distribution")

plt.axvline(
    portfolio_risk.loc["Equal_Weight", "Historical_VaR_99"] * 100,
    linestyle="--",
    label="Historical VaR",
)

plt.axvline(
    portfolio_risk.loc["Equal_Weight", "Historical_ES_99"] * 100,
    linestyle="--",
    label="Historical ES",
)

plt.axvline(
    portfolio_risk.loc["Equal_Weight", "Gaussian_VaR_99"] * 100,
    linestyle=":",
    label="Gaussian VaR",
)

plt.axvline(
    portfolio_risk.loc["Equal_Weight", "Gaussian_ES_99"] * 100,
    linestyle=":",
    label="Gaussian ES",
)

plt.xlabel("Daily Return (%)")
plt.ylabel("Probability Density")
plt.title("99% VaR and Expected Shortfall")
plt.legend()
plt.tight_layout()
plt.savefig(figures_directory / "portfolio_tail_risk.pdf")
plt.close()


# Now I want to compare the historical and Gaussian estimates for
# all 499 stocks. I'm going to use a scatter plot where each point
# represents a stock. If the two methods gave us the same estimate,
# the point would be on the line y = x.
# References:
# https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.scatter.html

for measure in ["VaR", "ES"]:

    historical = risk_estimates[f"Historical_{measure}_99"] * 100
    gaussian = risk_estimates[f"Gaussian_{measure}_99"] * 100

    lower = min(historical.min(), gaussian.min())
    upper = max(historical.max(), gaussian.max())

    plt.figure(figsize=(8, 8))

    plt.scatter(gaussian, historical, alpha=0.5, s=15, label="Individual Securities")

    plt.plot([lower, upper], [lower, upper], linestyle="--", label="Equal Estimates")

    plt.xlabel(f"Gaussian {measure} (%)")
    plt.ylabel(f"Historical {measure} (%)")
    plt.title(f"Historical vs Gaussian {measure} at 99%")
    plt.axis("equal")
    plt.legend()
    plt.tight_layout()

    plt.savefig(figures_directory / f"historical_vs_gaussian_{measure}.pdf")

    plt.close()


# Now I want to see how diversification affects the risk of a portfolio.
# Because the VaR and Expected Shortfall values are negative I'm going
# to multiply them by -1 here. This way a higher value on the graph
# means that the portfolio has more risk.
# I'm using a logarithmic scale for the number of stocks so that we
# can more clearly see what happens when the portfolio is small.
# Reference:
# https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.xscale.html

plt.figure(figsize=(10, 6))

plt.plot(
    diversification.index,
    diversification["Standard_Deviation"] * 100,
    marker="o",
    label="Standard Deviation",
)

for measure in [
    "Historical_VaR_99",
    "Historical_ES_99",
    "Gaussian_VaR_99",
    "Gaussian_ES_99",
]:

    plt.plot(
        diversification.index,
        -diversification[measure] * 100,
        marker="o",
        label=measure.replace("_", " "),
    )

plt.xscale("log")
plt.xticks(diversification.index, diversification.index)

plt.xlabel("Number of Securities")
plt.ylabel("Risk Magnitude (%)")
plt.title("Effect of Diversification on Portfolio Risk")
plt.legend()
plt.grid(alpha=0.2)
plt.tight_layout()
plt.savefig(figures_directory / "diversification.pdf")
plt.close()


# Finally I want to see the distribution of excess kurtosis across
# the stocks in our dataset. A normal distribution has an excess
# kurtosis of 0. This gives us another way to investigate how reasonable
# our assumption of normally distributed returns is.
# Reference:
# https://en.wikipedia.org/wiki/Kurtosis

plt.figure(figsize=(10, 6))

plt.hist(
    risk_estimates["Excess_Kurtosis"], bins=40, alpha=0.7, label="Individual Securities"
)

plt.axvline(0, linestyle="--", label="Normal Distribution")

plt.axvline(
    risk_estimates["Excess_Kurtosis"].median(),
    linestyle=":",
    label="Median Excess Kurtosis",
)

plt.xlabel("Excess Kurtosis")
plt.ylabel("Number of Securities")
plt.title("Distribution of Excess Kurtosis")
plt.legend()
plt.tight_layout()
plt.savefig(figures_directory / "excess_kurtosis.pdf")
plt.close()


# I also want some numerical results that we can refer to in our report
# instead of having to estimate everything from the graphs.
# Because our estimates are negative, a historical estimate that is
# less than the Gaussian estimate represents a more severe loss.

for confidence in [95, 99]:
    for measure in ["VaR", "ES"]:

        historical = risk_estimates[f"Historical_{measure}_{confidence}"]

        gaussian = risk_estimates[f"Gaussian_{measure}_{confidence}"]

        count = (historical < gaussian).sum()
        percentage = count / len(risk_estimates) * 100

        print(f"\n{confidence}% {measure}")
        print("Historical Mean:", historical.mean() * 100)
        print("Gaussian Mean:", gaussian.mean() * 100)
        print("Historical More Severe:", count)
        print("Percentage:", percentage)

print("\nExcess Kurtosis:")
print(risk_estimates["Excess_Kurtosis"].describe())

print("\nStocks with Positive Excess Kurtosis:")
print((risk_estimates["Excess_Kurtosis"] > 0).sum())

print("\nFigures saved to:", figures_directory)

# I want to see which stocks have the highest excess kurtosis because
# some of the values in our distribution are unusually large.
# Reference:
# https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.nlargest.html

print("\nStocks with the Highest Excess Kurtosis:")
print(risk_estimates.nlargest(5, "Excess_Kurtosis").to_string())

# I also want to see which stocks have the largest disagreement
# between our historical and Gaussian estimates of Expected Shortfall.

es_difference = risk_estimates["Historical_ES_99"] - risk_estimates["Gaussian_ES_99"]

print("\nLargest Differences in Expected Shortfall:")
print(es_difference.abs().nlargest(5))

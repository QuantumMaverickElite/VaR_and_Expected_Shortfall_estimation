import pandas as pd
import pathlib
import numpy as np
from scipy.stats import norm


# Historical VaR
# The idea here is that we don't know the actual distribution of returns.
# What we can do though is use the empirical distribution that we have
# from our historical observations.
# I'm going to use inverted_cdf because I want the quantile to come from
# the empirical distribution rather than interpolate between observations.
# References:
# https://en.wikipedia.org/wiki/Value_at_risk
# https://en.wikipedia.org/wiki/Empirical_distribution_function
# https://numpy.org/doc/stable/reference/generated/numpy.quantile.html
def historical_var(data, confidence):
    alpha = round(1 - confidence, 10)
    return np.quantile(data, alpha, method="inverted_cdf")


# Historical Expected Shortfall
# What I want to find here is the average return in the worst alpha
# portion of our distribution.
# The issue is that the number of observations in the tail might not be
# an integer. For example, 1% of 250 observations is 2.5 observations.
# What I'm going to do is take the worst 2 observations and give half
# the weight to the third observation in this example.
# References:
# https://en.wikipedia.org/wiki/Expected_shortfall
# https://arxiv.org/abs/cond-mat/0104295
# https://numpy.org/doc/stable/reference/generated/numpy.sort.html
def historical_es(data, confidence):
    alpha = round(1 - confidence, 10)
    sorted_returns = np.sort(data)
    tail_size = round(len(sorted_returns) * alpha, 10)

    n = int(tail_size)
    remainder = tail_size - n

    tail_sum = sorted_returns[:n].sum()

    if remainder > 0:
        tail_sum += remainder * sorted_returns[n]

    return tail_sum / tail_size


# Gaussian VaR
# Here I'm going to assume that our returns follow a normal distribution.
# Because we know the mean and standard deviation of our sample, we can
# use the inverse CDF of the standard normal distribution to find our VaR.
# References:
# https://en.wikipedia.org/wiki/Normal_distribution
# https://en.wikipedia.org/wiki/Quantile_function
# https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.norm.html
def gaussian_var(data, confidence):
    alpha = round(1 - confidence, 10)
    mean = data.mean()
    std = data.std(ddof=1)
    z = norm.ppf(alpha)

    return mean + std * z


# Gaussian Expected Shortfall
# We are still assuming that the returns follow a normal distribution.
# Instead of finding the quantile though, we want to find the average
# return in the tail of that distribution.
# References:
# https://en.wikipedia.org/wiki/Expected_shortfall
# https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.norm.html
def gaussian_es(data, confidence):
    alpha = round(1 - confidence, 10)
    mean = data.mean()
    std = data.std(ddof=1)
    z = norm.ppf(alpha)

    return mean - std * norm.pdf(z) / alpha


# What I plan to do here is estimate the VaR and Expected Shortfall for
# each of the stocks that we have in our returns dataset. I want to compare
# the historical estimates to the estimates that we would get if we assumed
# that the returns were normally distributed.
# I'm putting this portion of the code into a main function because I want
# to use the functions that I defined above in other scripts without having
# to run this entire script again.
def main():

    # First I'm going to import the returns that we calculated in returns.py.
    # I'm using the same method as before to get the most recent file.
    directory = pathlib.Path("data/returns")
    files = list(directory.glob("*.csv"))
    newest_file = max(files)
    returns = pd.read_csv(newest_file, parse_dates=True, index_col=0)

    # I want to make sure that there are no missing or infinite values before
    # calculating any of the risk measures.
    # Reference:
    # https://numpy.org/doc/stable/reference/generated/numpy.isfinite.html
    if not np.isfinite(returns.to_numpy()).all():
        raise ValueError("The returns dataset contains invalid values.")

    # For now I want to look at two confidence levels, 95% and 99%.
    # Because we are looking at returns rather than losses, we want to look
    # at the lower 5% and 1% of our distribution.
    confidence_levels = [0.95, 0.99]

    # Now that I have the functions for estimating VaR and Expected Shortfall,
    # I'm going to apply each function to each of the stocks in our dataset.
    # I also want to keep the mean, standard deviation, skewness and excess
    # kurtosis of the returns so that we can compare them to our risk estimates.
    # References:
    # https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.apply.html
    # https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.skew.html
    # https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.kurt.html
    risk_estimates = pd.DataFrame(index=returns.columns)
    risk_estimates.index.name = "Ticker"

    risk_estimates["Mean"] = returns.mean()
    risk_estimates["Standard_Deviation"] = returns.std()
    risk_estimates["Skewness"] = returns.skew()
    risk_estimates["Excess_Kurtosis"] = returns.kurt()

    for confidence in confidence_levels:
        level = int(confidence * 100)

        risk_estimates[f"Historical_VaR_{level}"] = returns.apply(
            historical_var, confidence=confidence
        )

        risk_estimates[f"Historical_ES_{level}"] = returns.apply(
            historical_es, confidence=confidence
        )

        risk_estimates[f"Gaussian_VaR_{level}"] = returns.apply(
            gaussian_var, confidence=confidence
        )

        risk_estimates[f"Gaussian_ES_{level}"] = returns.apply(
            gaussian_es, confidence=confidence
        )

    # Now I want to check that the Expected Shortfall is less than or equal
    # to the corresponding VaR. Because we are using returns, the Expected
    # Shortfall should represent a return that is at least as bad as the VaR.
    for confidence in confidence_levels:
        level = int(confidence * 100)

        assert (
            risk_estimates[f"Historical_ES_{level}"]
            <= risk_estimates[f"Historical_VaR_{level}"] + 1e-12
        ).all()

        assert (
            risk_estimates[f"Gaussian_ES_{level}"]
            <= risk_estimates[f"Gaussian_VaR_{level}"] + 1e-12
        ).all()

    print(risk_estimates)
    print(risk_estimates.describe())

    # Finally I'm going to save all of the risk estimates so that we can
    # use them later to compare the different stocks and create our graphs.
    p = pathlib.Path("results")
    p.mkdir(parents=True, exist_ok=True)

    destination = p / f"risk_{newest_file.name}"
    risk_estimates.to_csv(path_or_buf=destination)


# I only want to execute the main function if I'm running risk.py directly.
# If I'm importing the functions from another script I don't want to
# calculate all of the individual risk estimates again.
# Reference:
# https://docs.python.org/3/library/__main__.html
if __name__ == "__main__":
    main()

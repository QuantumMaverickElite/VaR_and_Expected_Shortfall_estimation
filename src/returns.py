import pandas as pd
import pathlib

# What I plan to do is import the cleaned data then calculate daily percentage returns
# I will then remove the first undefined return observation
# Verify that my return matrix has no missing values
# Save the returns to data/returns/
directory = pathlib.Path("data/cleaned")
files = list(directory.glob("*.csv"))
newest_file = max(files)
cleaned_information = pd.read_csv(newest_file, parse_dates=True, index_col=0)

# Reference: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.pct_change.html
# This calculates the daily returns and drops the first row because we don't have the info in
# this set to know what the return would be for the first day.
returns = cleaned_information.pct_change(fill_method=None).dropna(axis=0)
print(returns)

p = pathlib.Path("data/returns")
destination = p / newest_file.name
returns.to_csv(path_or_buf=destination)

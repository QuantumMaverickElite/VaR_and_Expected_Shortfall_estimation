import pandas as pd
import pathlib
import numpy as np

# What I plan to do is import the data that we extracted. The data is in data/processed.
# The issue is that our naming convention makes it so that the specific files there are sorted
# by date. What I'm going to do is have this script take the most recent file from there.
# References: https://docs.python.org/3/library/pathlib.html#pathlib.Path.glob
# https://docs.python.org/3/builtins/functions.html#max
# https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html
directory = pathlib.Path("data/processed")
files = list(directory.glob("*.csv"))
newest_file = np.max(files)
trading_information = pd.read_csv(newest_file, sep=",", parse_dates=True, index_col=0)

# Now I plan to clean the matrix up. Meaning, some values are missing.
# We want everything to be clean. I also plan to interploate the missing values.
# That way missing data will be smoothed over.
# References: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sum.html
# https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.isna.html
# https://pandas.pydata.org/docs/user_guide/indexing.html#boolean-indexing
missing_data = trading_information.isna().sum(axis=0, skipna=True, numeric_only=False)
print(missing_data.sum())
print(missing_data[missing_data > 0])

# After seeing the missing data their are 4 stocks that are missing data: FDXF, HONA, SNDK, VYLR
# I'm gonna investigate SNDK because it's only missing a few values.
# If reasonable I will interploate. If not then I will drop it.
# References: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.drop.html
tickers_to_remove = missing_data[missing_data > 5].index
print(tickers_to_remove)
cleaned_data = trading_information.drop(columns=tickers_to_remove)
recheck_missing_data = cleaned_data.isna().sum(axis=0, skipna=True, numeric_only=False)
print(recheck_missing_data[recheck_missing_data > 0])

# investigate SNDK
print(trading_information["SNDK"])
# After evaluating I will not keep SNDK. It was not a few spars values that are missing.
# What is missing is the previous 5 trading days.
tickers_to_remove = missing_data[missing_data > 0].index
cleaned_data = trading_information.drop(columns=tickers_to_remove)
recheck_missing_data = cleaned_data.isna().sum(axis=0, skipna=True, numeric_only=False)
print(recheck_missing_data[recheck_missing_data > 0])

print(cleaned_data.shape)
print(recheck_missing_data.sum())

# Now I am just saving the cleaned data to a CSV.
# References: https://docs.python.org/3/library/pathlib.html#pathlib.PurePath.name
p = pathlib.Path("data/cleaned")
destination = p / newest_file.name
cleaned_data.to_csv(path_or_buf=destination)

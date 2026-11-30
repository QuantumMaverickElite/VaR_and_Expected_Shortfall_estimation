import yfinance as yf
import pandas as pd
import datetime as date

# Here I'm trying to pull the 500 tickers in the S&P 500 so that I can later use
# yfinance to extract the price data on them. I used the storage_options="User-Agent"
# because without it I was getting 403 Errors. References: https://foundation.wikimedia.org/wiki/Policy:Wikimedia_Foundation_User-Agent_Policy
# https://pandas.pydata.org/docs/reference/api/pandas.read_html.html
url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
df_wikipedia_table_of_information = pd.read_html(
    url,
    match="Symbol",
    index_col=0,
    storage_options={
        "User-Agent": "VaRResearch/1.0(contact: elijah.alayev@stonybrook.edu)"
    },
)

# Now that I have the information from wikipedia I'm going to extract the list of
# tickers from the table that I have.
# References: https://pandas.pydata.org/docs/reference/api/pandas.Index.to_list.html
# https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.index.html
df_tickers = df_wikipedia_table_of_information[0].index.to_list()

# After running a test I found that I have 503 tickers because some companies have more than 1 type of share
# I'm going to clean the list up for now so that yfinance can read it.
# I'm going to use python's list comprehensions and the str.replace() for this.
# References: https://docs.python.org/3/builtins/stdtypes.html#str.replace
# https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions
df_cleaned_tickers = [x.replace(".", "-") for x in df_tickers]

# Now that the data is cleaned up I'm going to download the data about the tickers from yfinance.
# References: https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html
# I used the auto_adjust function so that the price accounts for dividends and stock splits.
df_ticker_data = yf.download(
    df_cleaned_tickers, period="1y", interval="1d", auto_adjust=True
)

# Now I'm going to save the downloaded data to a CSV file.
# References: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_csv.html
df_ticker_data.to_csv(
    path_or_buf=f"data/raw/sp500_{date.date.today().isoformat()}.csv", sep=","
)
# Above I used today's date because that is the nature of how we extracted the data.
# References: https://docs.python.org/3/library/datetime.html#datetime.date.today
# https://docs.python.org/3/library/datetime.html#datetime.date.isoformat

# Now I'm going to extract the closing price and the dates because that is what we are going to use in our model for now.
# References: https://pandas.pydata.org/docs/user_guide/advanced.html#basic-indexing-on-axis-with-multiindex
df_date_and_closing_price = df_ticker_data["Close"]
df_date_and_closing_price.to_csv(
    path_or_buf=f"data/processed/sp500_{date.date.today().isoformat()}.csv", sep=","
)

import pandas as pd
import time
from data.candle import Candle
from data.intraday import Intraday
from data.session import SessionTimes
from data.day import Daily
from data.average import Average
from data.trend import Trend
from data.features import Pattern

PATH = "./output"
OUT_PATH = "./research/price_data"
SYMBOL = "GBPUSD"
FILE = f"{SYMBOL}_15mins_1yr_End_20260311.csv"
df = pd.read_csv(f"{PATH}/{FILE}")
#clean IBKR data
df.drop(columns=["Volume", "WAP", "BarCount"], inplace=True)
data = df
# set date to datetimeindex
data["Date"] = pd.DatetimeIndex(data["Date"],tz="Europe/London")
data.set_index("Date", inplace=True)
data = data.tz_convert("US/Eastern")

# set row index
pd.options.display.max_rows = 100
start_time = time.perf_counter()
data["Idx"] = df.index.argsort()
data =  Candle().vectorised_apply(data)
iday = Intraday(data)
data = iday.vectorised_apply()
data = iday.non_vectorised_apply()
daily = Daily(data)
data = daily.non_vectorised_apply()
average = Average(data)
data = average.vectorised_apply()
trend = Trend(data)
data = trend.vectorised_apply()
data = trend.non_vectorised_apply()
session = SessionTimes(data)
data = session.non_vectorised_apply()


end_time = time.perf_counter()
print(data.loc["2026-03-05 17:15:00-05:00":"2026-03-06 16:45:00-05:00"].tail(100))
print(f"Execution Time: {end_time - start_time}")
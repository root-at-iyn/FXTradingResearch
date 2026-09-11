import pandas as pd
import time
from data.candle import Candle
from data.intraday import Intraday
from data.session import SessionTimes
from data.day import Daily
from data.average import Average
from data.trend import Trend
import numpy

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
print(data.tail(100))
print(f"Execution Time: {end_time - start_time}")
# tyo_high = numpy.where(session.daily_session_list[-53].between_time("19:00","02:00")["High"] == session.daily_session_list[-53].between_time("19:00","02:00")["High"].max())
# print(session.daily_session_list[-53].between_time("19:00","02:00"))
# print(tyo_high[0].min())
# print(session.daily_session_list[-53].between_time("19:00","02:00").first_valid_index())
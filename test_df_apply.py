import pandas as pd
import time
from data.candle import Candle
from data.intraday import Intraday
from data.session import SessionTimes
from data.day import Daily
from data.average import Average
from data.trend import Trend
from data.features import Pattern
from data.momentum import Momentum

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
momentum = Momentum(data)
data = momentum.vectorised_apply()
session = SessionTimes(data)
data = session.non_vectorised_apply()


end_time = time.perf_counter()
# "2026-02-24 17:15:00-05:00":"2026-02-25 16:45:00-05:00"
# "2025-12-02 17:15:00-05:00":"2025-12-03 16:45:00-05:00" uptrend example
# print(data.query("(Iday_Idx == 36 or Iday_Idx == 56) and BS_SMA_CHG >= 24")[["SMA_CC", "SMA16_Deg", "BS_SMA_CHG", "High_LT_SMA", "Low_GT_SMA"]].tail(100))
# "ILR_0 == 1 or ILR_1 == 1"
# "Iday_Idx == 56 and Iday_Range < (ADR_14 * 0.5)""
print(data.query("FEU > 0 ")[["Close_Pct_High", "FEU", "ATR_12", "Range","TYO_PS_High", "TYO_PS_Low"]].head(100))
# print(data["2025-03-20 17:15:00-04:00":"2025-03-21 16:45:00-04:00"][["Close_Pct_DHigh", "ENG_HAM", "ENG_IHAM", "ATR_12", "Range", "Close_Pct_High"]].head(100))
print(f"Execution Time: {end_time - start_time}")
# print(data.loc[(data["Day_Idx"] > 254) & (data["Day_Idx"] < 256)][["Day_Idx","Iday_High","Iday_Low"]])
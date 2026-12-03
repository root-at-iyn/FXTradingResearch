import pandas as pd
import time
from pkg.data.candle import Candle
from pkg.data.intraday import Intraday
from pkg.data.session import SessionTimes
from pkg.data.day import Daily
from pkg.data.average import Average
from pkg.data.trend import Trend
from pkg.data.features import Pattern
from pkg.data.momentum import Momentum


def build_df(path, symbol, file):
    PATH = path
    SYMBOL = symbol
    FILE = file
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
    return data

if __name__ == '__main__':
    PATH = "./output"
    SYMBOL = "GBPUSD"
    FILE = f"{SYMBOL}_15mins_1yr_End_20260311.csv"
    start_time = time.perf_counter()
    data = build_df(PATH, SYMBOL, FILE)
    end_time = time.perf_counter()
    # "2026-02-24 17:15:00-05:00":"2026-02-25 16:45:00-05:00"
    # "2025-12-02 17:15:00-05:00":"2025-12-03 16:45:00-05:00" uptrend example
    # print(data.query("(Iday_Idx == 36 or Iday_Idx == 56) and BS_SMA_CHG >= 24")[["SMA_CC", "SMA16_Deg", "BS_SMA_CHG", "High_LT_SMA", "Low_GT_SMA"]].tail(100))
    # "ILR_0 == 1 or ILR_1 == 1"
    # "Iday_Idx == 56 and Iday_Range < (ADR_14 * 0.5)""
    print(data.query("REJ_H > 0 or REJ_L > 0")[["Close_Pct_High", "R_REJ", "S_REJ", "ATR_12", "Range","TYO_High", "TYO_Low", "LDN_High", "LDN_Low","NY_High","NY_Low"]].head(100))
    # print(data["2025-03-20 17:15:00-04:00":"2025-03-21 16:45:00-04:00"][["Close_Pct_DHigh", "ENG_HAM", "ENG_IHAM", "ATR_12", "Range", "Close_Pct_High"]].head(100))
    print(f"Execution Time: {end_time - start_time}")
    # print(data.loc[(data["Day_Idx"] > 254) & (data["Day_Idx"] < 256)][["Day_Idx","Iday_High","Iday_Low"]])
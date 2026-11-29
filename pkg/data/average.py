from pandas import DataFrame, Series
from numpy import atan, pi, array

class Average():
    """Handles calculations for price averages"""
    def __init__(self, df: DataFrame, pipsize: float = 0.0001, tf_minutes: int = 15) -> None:
        self.pipsize = pipsize
        self.df = df
        self.tf_min = tf_minutes
        self.daily_range = []
        self.adr = None

    def ADR(self, df: Series, period: int):
        """Returns the average daily range for `period` trading sessions"""

        if int(df["Iday_Idx"]) == 1 and int(df["Idx"]) > 0:
            self.daily_range.append(df["Yday_High"] - df["Yday_Low"])
            if len(self.daily_range) >= period:
                avg = Series(self.daily_range).rolling(period).mean()
                self.adr = avg.iloc[-1]        
        return self.adr
        

    def vectorised_apply(self):
        # Simple Moving Averages (SMA)
        self.df["SMA4"] = self.df["Close"].rolling(4).mean()
        self.df["SMA8"] = self.df["Close"].rolling(8).mean()
        self.df["SMA16"] = self.df["Close"].rolling(16).mean()
        self.df["SMA32"] = self.df["Close"].rolling(32).mean()
        self.df["SMA192"] = self.df["Close"].rolling(192).mean()
        # Bollinger Band
        self.df["SMA16_STD"] = self.df["Close"].rolling(16).std()
        self.df["BB_Upper_16_2"] = self.df["SMA16"] + (self.df["SMA16_STD"]*2)
        self.df["BB_Lower_16_2"] = self.df["SMA16"] - (self.df["SMA16_STD"]*2)
        # Price to SMA difference as a Percentage of SMA
        self.df["Close_Pct_SMA"] = \
            (abs(self.df["Close"] - self.df["SMA16"]) / self.df["SMA16"]).round(6) * 100
        self.df["High_Pct_SMA"] = \
            (abs(self.df["High"] - self.df["SMA16"]) / self.df["SMA16"]).round(6) * 100
        self.df["Low_Pct_SMA"] = \
            (abs(self.df["Low"] - self.df["SMA16"]) / self.df["SMA16"]).round(6) * 100
        # Average True Range
        self.df["H_Prev_C_Diff"] = self.df["High"] - self.df["Close"].shift(1)
        self.df["L_Prev_C_Diff"] = self.df["Low"] - self.df["Close"].shift(1)
        self.df["True_Range"] = \
            self.df[["Range", "H_Prev_C_Diff", "L_Prev_C_Diff"]].max(axis=1)
        self.df["ATR_4"] = self.df["True_Range"].rolling(4).mean()
        self.df["ATR_12"] = self.df["True_Range"].rolling(12).mean()
        self.df["ATR_16"] = self.df["True_Range"].rolling(16).mean()
        # Range over 4 periods
        self.df["High_4"] = array(
            [self.df["High"],self.df["High"].shift(1),
             self.df["High"].shift(2),self.df["High"].shift(3)]
             ).max(axis=0)
        self.df["Low_4"] = array(
            [self.df["Low"],self.df["Low"].shift(1),
             self.df["Low"].shift(2),self.df["Low"].shift(3)]
             ).min(axis=0)
        self.df["Range_4"] = self.df["High_4"] - self.df["Low_4"]
        # # Simple Moving Average Slopes
        self.df["SMA4_Slope"] = ((self.df["SMA4"] - self.df["SMA4"].shift(1)) / 1) / self.pipsize
        self.df["SMA16_Slope"] = ((self.df["SMA16"] - self.df["SMA16"].shift(1)) / 1) / self.pipsize
        self.df["SMA32_Slope"] = ((self.df["SMA32"] - self.df["SMA32"].shift(1)) / 1) / self.pipsize
        self.df["SMA4_Deg"] = \
            (atan(self.df["SMA4_Slope"].to_numpy()) * (180/pi))
        self.df["SMA16_Deg"] = \
            (atan(self.df["SMA16_Slope"].to_numpy()) * (180/pi))
        self.df["SMA32_Deg"] = \
            (atan(self.df["SMA32_Slope"].to_numpy()) * (180/pi))
        self.df["ADR_14"] = self.df["Yday_Range"].rolling(14 * int((60 / self.tf_min) * 24)).mean()
        # Slope Angle Averages
        self.df["SMA4_Deg_Avg_4"] = self.df["SMA4_Deg"].rolling(4).mean()
        self.df["SMA16_Deg_Avg_4"] = self.df["SMA16_Deg"].rolling(4).mean()
        self.df["SMA32_Deg_Avg_4"] = self.df["SMA32_Deg"].rolling(4).mean()

        self.df["SMA16_Deg_Avg_16"] = self.df["SMA16_Deg"].rolling(16).mean()

        # Non Vectorised  
        
        return self.df
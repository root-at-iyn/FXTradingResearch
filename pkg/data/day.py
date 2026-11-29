from pandas import DataFrame, Series, Timedelta, NA

class Daily():
    """Class to handle daily references"""

    def __init__(self, df: DataFrame, timeframe: int = 15) -> None:
        self.df = df
        self.day_idx = 0
        self.nbr_daily_bars = (60 / timeframe) * 24
        self.yday_high = None
        self.yday_low = None
        self.yday_open = None
        self.yday_close = None

    def day_index(self, df:Series):
        """Returns the index of each daily trading session 
        where each session starts at 17:15 and ends at 16:45"""
        if df["Iday_Idx"] == 1:
            self.day_idx +=1
        return self.day_idx
    

    def yesterday_high(self, df: Series):
        """Return the high of yesterday's session"""
        if int(df["Iday_Idx"]) == 1 and int(df["Idx"]) > 0:
            self.yday_high = \
                self.df["Iday_High"].iat[int(df["Idx"])-int(df["Iday_Idx"])]
        return self.yday_high

    def yesterday_low(self, df: Series):
        """Return the low of yesterday's session"""
        if int(df["Iday_Idx"]) == 1 and int(df["Idx"]) > 0:
            self.yday_low = \
                self.df["Iday_Low"].iat[int(df["Idx"])-int(df["Iday_Idx"])]
        return self.yday_low
    
    def yesterday_open(self, df: Series):
        """Return the open of yesterday's session"""
        if int(df["Iday_Idx"]) == 1 and int(df["Idx"]) > 0:
            self.yday_open = self.df["Open"].iat[int(df["Idx"])-int(self.nbr_daily_bars-1)]
        return self.yday_open

    def yesterday_close(self, df: Series):
        """Return the close of yesterday's session"""
        if int(df["Iday_Idx"]) == 1 and int(df["Idx"]) > 0:
            self.yday_close = \
                self.df["Close"].iat[int(df["Idx"])-int(df["Iday_Idx"])]
        return self.yday_close

    def non_vectorised_apply(self):
        """Apply Daily reference features 
        as column to pandas dataframe"""
        self.df["Day_Idx"] = self.df.apply(self.day_index, axis=1)
        self.df["Yday_High"] = self.df.apply(self.yesterday_high, axis=1)
        self.df["Yday_Low"] = self.df.apply(self.yesterday_low, axis=1)
        self.df["Yday_Open"] = self.df.apply(self.yesterday_open, axis=1)
        self.df["Yday_Close"] = self.df.apply(self.yesterday_close, axis=1)
        self.df["Yday_Range"] = self.df["Yday_High"] - self.df["Yday_Low"]
        return self.df


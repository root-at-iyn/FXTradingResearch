from pandas import Series, DataFrame

class Intraday():
    def __init__(
            self, 
            df: DataFrame,
            hour_start_of_day: int = 17, 
            tf_minutes: int = 15
            ) -> None:
        self.tf_minutes = tf_minutes
        self.hour_start_of_day = hour_start_of_day
        self.index_count = 0
        self.dhigh = 0
        self.dlow = 0
        self.dhighest_close = 0
        self.dlowest_close = 0
        self.df = df

    def high(self, df: Series):
        """Returns the high of the intraday session"""
        
        if df["Iday_Idx"] == 1:
            self.dhigh = df["High"]
        elif df["High"] > self.dhigh:
            self.dhigh = df["High"]
        return self.dhigh

    def highest_close(self, df: Series):
        """Returns the highest close of the intraday session"""
        
        if df["Iday_Idx"] == 1:
            self.dhighest_close = df["Close"]
        elif df["Close"] > self.dhighest_close:
            self.dhighest_close = df["Close"]
        return self.dhighest_close
        
    def low(self, df: Series):
        """Returns the low of the intraday session"""
        
        if df["Iday_Idx"] == 1:
            self.dlow = df["Low"]
        elif df["Low"] < self.dlow:
            self.dlow = df["Low"]
        return self.dlow
    
    def lowest_close(self, df: Series):
        """Returns the highest close of the intraday session"""
        
        if df["Iday_Idx"] == 1:
            self.dlowest_close = df["Close"]
        elif df["Close"] < self.dlowest_close:
            self.dlowest_close = df["Close"]
        return self.dlowest_close

    def vectorised_apply(self):
        """Returns Intraday Index"""
        # Intraday Index
        df = self.df
        df["Iday_Idx"] = \
            (((df.index.hour + (24 - self.hour_start_of_day)) * (60 / self.tf_minutes)) \
             + (df.index.minute /self.tf_minutes )) % ((60 / self.tf_minutes) * 24)
        return df

    def non_vectorised_apply(self):
        """Apply Intraday features as columns to pandas dataframe"""
        # Non-Vectorised
        self.df["Iday_High"] = self.df.apply(self.high, axis=1)
        self.df["Iday_Low"] = self.df.apply(self.low, axis=1)
        self.df["Iday_HClose"] = self.df.apply(self.highest_close, axis=1)
        self.df["Iday_LClose"] = self.df.apply(self.lowest_close, axis=1)
        # Vectorised
        self.df["Iday_Range"] = self.df["Iday_High"] - self.df["Iday_Low"]
        self.df["Close_Pct_DHigh"] = (self.df["Iday_High"] - self.df["Close"]) / self.df["Iday_Range"]
        self.df["Open_Pct_DHigh"] = (self.df["Iday_High"] - self.df["Open"]) / self.df["Iday_Range"]
        
        return self.df


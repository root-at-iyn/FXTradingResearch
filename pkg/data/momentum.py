from pandas import Series, DataFrame

class Momentum():
    """Handles momentum-based features"""

    def __init__(self, df: DataFrame) -> None:
        self.df = df

    def vectorised_apply(self):
        """Apply momentum-based features on the dataframe"""
        # Close > SMA4 7 periods
        self.df["C_GT_SMA4_7"] = \
            (self.df["Close"].shift(0) > self.df["SMA4"].shift(0)) & \
            (self.df["Close"].shift(1) > self.df["SMA4"].shift(1)) & \
            (self.df["Close"].shift(2) > self.df["SMA4"].shift(2)) & \
            (self.df["Close"].shift(3) > self.df["SMA4"].shift(3)) & \
            (self.df["Close"].shift(4) > self.df["SMA4"].shift(4)) & \
            (self.df["Close"].shift(5) > self.df["SMA4"].shift(5)) & \
            (self.df["Close"].shift(6) > self.df["SMA4"].shift(6))
        # Close < SMA4 7 periods
        self.df["C_LT_SMA4_7"] = \
            (self.df["Close"].shift(0) < self.df["SMA4"].shift(0)) & \
            (self.df["Close"].shift(1) < self.df["SMA4"].shift(1)) & \
            (self.df["Close"].shift(2) < self.df["SMA4"].shift(2)) & \
            (self.df["Close"].shift(3) < self.df["SMA4"].shift(3)) & \
            (self.df["Close"].shift(4) < self.df["SMA4"].shift(4)) & \
            (self.df["Close"].shift(5) < self.df["SMA4"].shift(5)) & \
            (self.df["Close"].shift(6) < self.df["SMA4"].shift(6))
        # Bullish Momentum
        self.df["Momentum"] = 0
        self.df.loc[(self.df["C_GT_SMA4_7"] == True), "Momentum"] = 1
        self.df.loc[(self.df["C_LT_SMA4_7"] == True), "Momentum"] = -1


        return self.df
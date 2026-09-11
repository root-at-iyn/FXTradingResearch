from pandas import Series, DataFrame, Timedelta
from numpy import ndarray

class Trend():
    """Class to handle trend related features
    
    Trends have 3 key attributes:
    1. Time: patterns occur over time but can vary for different time periods
    2. Direction: the pattern must move in a particular direction over time
    3. Strength: the pattern should indicate whether its strong or weak
    """

    def __init__(self, df: DataFrame) -> None:
        self.df = df
        self.sma_not_crossed = 0

    def closes_gt_sma(self, df: Series, sma: str):
        """Return the number of bars since 
        the closing price has remained above the SMA"""
        if df["Close"] > df[sma]:
            self.close_gt_sma += 1
        else:
            self.close_gt_sma = 0
        return self.close_gt_sma

    def closes_lt_sma(self, df: Series, sma: str):
        """Return the number of bars since 
        the closing price has remained below the SMA"""
        if df["Close"] < df[sma]:
            self.close_lt_sma += 1
        else:
            self.close_lt_sma = 0
        return self.close_lt_sma

    def bars_since_sma_cross(self, df: Series, fast_sma: ndarray, slow_sma: ndarray):
        """Return the number of bars since 
        fast_sma and slow_sma crossed"""
        idx = int(df["Idx"])
        if fast_sma[idx-1] < slow_sma[idx-1] \
            and fast_sma[idx] > slow_sma[idx]:
            self.sma_not_crossed = 0
        elif fast_sma[idx-1] > slow_sma[idx-1] \
            and fast_sma[idx] < slow_sma[idx]:
            self.sma_not_crossed = 0
        else:
            self.sma_not_crossed +=1
        return self.sma_not_crossed


    def vectorised_apply(self):

        # Nbr Bars Close > SMA 
        # Up Trend Over 4 Periods
        self.df["C_GT_SMA4_4"] = \
            (self.df["Close"].shift(0) > self.df["SMA4"].shift(0)) & \
            (self.df["Close"].shift(1) > self.df["SMA4"].shift(1)) & \
            (self.df["Close"].shift(2) > self.df["SMA4"].shift(2)) & \
            (self.df["Close"].shift(3) > self.df["SMA4"].shift(3))
        self.df["C_GT_SMA8_4"] = \
            (self.df["Close"].shift(0) > self.df["SMA8"].shift(0)) & \
            (self.df["Close"].shift(1) > self.df["SMA8"].shift(1)) & \
            (self.df["Close"].shift(2) > self.df["SMA8"].shift(2)) & \
            (self.df["Close"].shift(3) > self.df["SMA8"].shift(3))
        self.df["C_GT_SMA16_4"] = \
            (self.df["Close"].shift(0) > self.df["SMA16"].shift(0)) & \
            (self.df["Close"].shift(1) > self.df["SMA16"].shift(1)) & \
            (self.df["Close"].shift(2) > self.df["SMA16"].shift(2)) & \
            (self.df["Close"].shift(3) > self.df["SMA16"].shift(3))
        self.df["C_GT_SMA32_4"] = \
            (self.df["Close"].shift(0) > self.df["SMA32"].shift(0)) & \
            (self.df["Close"].shift(1) > self.df["SMA32"].shift(1)) & \
            (self.df["Close"].shift(2) > self.df["SMA32"].shift(2)) & \
            (self.df["Close"].shift(3) > self.df["SMA32"].shift(3))
        # Down Trend Over 4 Periods
        self.df["C_LT_SMA4_4"] = \
            (self.df["Close"].shift(0) < self.df["SMA4"].shift(0)) & \
            (self.df["Close"].shift(1) < self.df["SMA4"].shift(1)) & \
            (self.df["Close"].shift(2) < self.df["SMA4"].shift(2)) & \
            (self.df["Close"].shift(3) < self.df["SMA4"].shift(3))
        self.df["C_LT_SMA8_4"] = \
            (self.df["Close"].shift(0) < self.df["SMA8"].shift(0)) & \
            (self.df["Close"].shift(1) < self.df["SMA8"].shift(1)) & \
            (self.df["Close"].shift(2) < self.df["SMA8"].shift(2)) & \
            (self.df["Close"].shift(3) < self.df["SMA8"].shift(3))
        self.df["C_LT_SMA16_4"] = \
            (self.df["Close"].shift(0) < self.df["SMA16"].shift(0)) & \
            (self.df["Close"].shift(1) < self.df["SMA16"].shift(1)) & \
            (self.df["Close"].shift(2) < self.df["SMA16"].shift(2)) & \
            (self.df["Close"].shift(3) < self.df["SMA16"].shift(3))
        self.df["C_LT_SMA32_4"] = \
            (self.df["Close"].shift(0) < self.df["SMA32"].shift(0)) & \
            (self.df["Close"].shift(1) < self.df["SMA32"].shift(1)) & \
            (self.df["Close"].shift(2) < self.df["SMA32"].shift(2)) & \
            (self.df["Close"].shift(3) < self.df["SMA32"].shift(3))
        # Trend Strength
        self.df["Up_Trend"] = self.df[["C_GT_SMA4_4", "C_GT_SMA8_4", "C_GT_SMA16_4", "C_GT_SMA32_4"]].sum(axis=1)
        self.df["Down_Trend"] = self.df[["C_LT_SMA4_4", "C_LT_SMA8_4", "C_LT_SMA16_4", "C_LT_SMA32_4"]].sum(axis=1)
        self.df["SMA_Trend_4"] = self.df["Up_Trend"] - self.df["Down_Trend"]
        

        return self.df

    def non_vectorised_apply(self):
        self.df["BS_SMA_X_16_32"] = self.df.apply(
            self.bars_since_sma_cross,
            axis=1,
            args=[self.df["SMA16"].to_numpy(),self.df["SMA32"].to_numpy()]
        )
        return self.df
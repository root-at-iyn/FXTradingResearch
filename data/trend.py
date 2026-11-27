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
        self.current_sma_trend = 0
        self.last_sma_trend = 0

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

    def highs_lt_sma(self, df: Series, sma: str):
        """Return the number of bars where
        the high remained below the SMA"""
        if df["High"] < df[sma]:
            self.high_lt_sma += 1
        else:
            self.high_lt_sma = 0
        return self.high_lt_sma

    def lows_gt_sma(self, df: Series, sma: str):
        """Return the number of bars where
        the low remained above the SMA"""
        if df["Low"] > df[sma]:
            self.low_gt_sma += 1
        else:
            self.low_gt_sma = 0
        return self.low_gt_sma
    
    def sma_angle_gt(self, df: Series, angle: int, sma_deg: str):
        """Return the number of bars the sma slope stayed above `angle`"""
        if df[sma_deg] >= angle:
            self.sma_angle_gt_count += 1
        else:
            self.sma_angle_gt_count = 0
        return self.sma_angle_gt_count

    
    def bars_since_sma_change(self, df: Series, sma: ndarray):
        """Return the number of bars since the sma
        changed direction (increase/decrease)
        """
        idx = int(df["Idx"])
        if sma[idx] > sma[idx-1]:
            self.sma_inc_count +=1
        else:
            self.sma_inc_count = 0
        if sma[idx] < sma[idx-1]:
            self.sma_dec_count +=1
        else:
            self.sma_dec_count = 0
        return self.sma_inc_count + self.sma_dec_count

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
    
    def sma_consecutive_close(
            self, 
            df: Series, 
            sma: ndarray, 
            close: ndarray, low: ndarray, high: ndarray):
        """Returns 1 if bar_0 closed beyond sma, and 
        bar_1 closed beyond the extreme of bar_0"""
        idx = int(df["Idx"])
        if close[idx-2] > sma[idx-2] \
        and close[idx-1] < sma[idx-1] \
        and close[idx] < low[idx-1]:
            return -1
        elif close[idx-2] < sma[idx-2] \
        and close[idx-1] > sma[idx-1] \
        and close[idx] > high[idx-1]:
            return 1
        else:
            return 0

    
    def trendline_upper(self, df: Series):
        """Return the price (y) of the trendline at each bar index (x)
        derived from two higer highs, or two lower highs
        
        Method to calculate:
        1. At the close of the day (16:45 EST), check if the today is has made a HH/HL,
        LH/LL, or LH/HL.
        2. If there is no existing upper trendline, compute the trendline across the 
        high of the current day and previous day `(y = mx + c)`. If the new trendline 
        has a daily close outside of the trendline when drawn, the trendline is not valid.
        3. If there is an existing trendline and the day has closed outside of it,
        then reset the trendline to zero.
        4. If there is an existing upper trendline and the lower trendline has a daily
        close outside of its trendline, redraw trendline to fit the new trend 
        (from previous day high to current day high)
        """
            

    def vectorised_apply(self):

        # Close > SMA Over 4 Periods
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
        # Close < SMA Over 4 Periods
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
        self.df["Closes_GT_SMA"] = self.df[["C_GT_SMA4_4", "C_GT_SMA8_4", "C_GT_SMA16_4", "C_GT_SMA32_4"]].sum(axis=1)
        self.df["Close_LT_SMA"] = self.df[["C_LT_SMA4_4", "C_LT_SMA8_4", "C_LT_SMA16_4", "C_LT_SMA32_4"]].sum(axis=1)
        self.df["Trend_Strength"] = self.df["Closes_GT_SMA"] - self.df["Close_LT_SMA"]
        # # Bar Trend
        self.df["Bar_Trend"] = 0
        self.df.loc[(self.df["High"] > self.df["High"].shift(1)) & (self.df["Low"] > self.df["Low"].shift(1)), "Bar_Trend"] = 1
        self.df.loc[(self.df["Low"] < self.df["Low"].shift(1)) & (self.df["High"] < self.df["High"].shift(1)), "Bar_Trend"] = -1

        return self.df

    def non_vectorised_apply(self):
        self.df["BS_SMA_X_16_32"] = self.df.apply(
            self.bars_since_sma_cross,
            axis=1,
            args=[self.df["SMA16"].to_numpy(),self.df["SMA32"].to_numpy()]
        )
        self.df["SMA_CC"] = self.df.apply(
            self.sma_consecutive_close,
            axis=1,
            args=[
                self.df["SMA16"].to_numpy(),
                self.df["Close"].to_numpy(),
                self.df["Low"].to_numpy(),
                self.df["High"].to_numpy(),
                
            ]
        )
        self.df["C_LT_SMA16"] = self.df.apply(
            self.closes_lt_sma,
            axis=1,
            args=["SMA16"]
        )
        self.df["C_GT_SMA16"] = self.df.apply(
            self.closes_gt_sma,
            axis=1,
            args=["SMA16"]
        )
        self.df["High_LT_SMA"] = self.df.apply(
            self.highs_lt_sma,
            axis=1,
            args=["SMA32"]
        )
        self.df["Low_GT_SMA"] = self.df.apply(
            self.lows_gt_sma,
            axis=1,
            args=["SMA32"]
        )
        self.df["BS_SMA_CHG"] = self.df.apply(self.bars_since_sma_change, axis=1, args=[self.df["SMA16"].to_numpy()])

        return self.df
    
    # Trend day
    # If > 20 highs below SMA32
    # sell at SMA
    # stop at high of bar
    # if price closes above prev bar high then exit
    # query for trend day: "BS_SMA_CHG >= 24 and Iday_Idx == 36 and (High_LT_SMA >= 24 or Low_GT_SMA >= 24)"

    # MA trade
    # If bar close above sma this is a signal
    # if another bar closes above high of signal bar, then trade direction has shifted up 
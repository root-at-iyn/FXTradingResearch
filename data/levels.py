from pandas import Series, DataFrame

class Significant():
    """Class to handle significant levels"""

    def __init__(self, df: DataFrame) -> None:
        self.df = df
        self.sig_high = None
        self.highest_sig_high = None
        self.sig_low = None
        self.lowest_sig_low = None

    def high(
            self, 
            df: Series, 
            iday_high: Series,
            day_idx: Series, 
            period: int = 8
            ):
        """
        Return if the Iday_High is significant in today's session
        """

        idx = int(df["Idx"])
        idh = iday_high
        
        # Reset significant intraday highs every trading day
        if df["Iday_Idx"] == 1:
            self.sig_high = set()
            self.highest_sig_high = None

        if idx >= period:
            if idh.iloc[idx] not in self.sig_high:
                # Check if the Iday High has been the same for `period`
                # Check if the High Low was created in this session
                if idh.iloc[idx] == idh.iloc[idx - period] \
                    and day_idx.iloc[idx - period] == day_idx.iloc[idx]:
                    self.sig_high.add(idh.iloc[idx])
                    self.highest_sig_high = idh.iloc[idx]

        return self.highest_sig_high

    def low(
            self, 
            df: Series, 
            iday_low: Series,
            day_idx: Series, 
            period: int = 8
            ):
        """
        Return if the Iday_Low is significant in today's session
        """

        idx = int(df["Idx"])
        idl = iday_low
        
        # Reset significant intraday lows every trading day
        if int(df["Iday_Idx"]) == 1:
            self.sig_low = set()
            self.lowest_sig_low = None

        if idx >= period:
            if idl.iloc[idx] not in self.sig_low:
                # Check if the Iday Low has been the same for `period`
                # Check if the Iday Low was created in this session
                if idl.iloc[idx] == idl.iloc[idx - period] \
                    and day_idx.iloc[idx - period] == day_idx.iloc[idx]:
                    self.sig_low.add(idl.iloc[idx])
                    self.lowest_sig_low = idl.iloc[idx]
        
        return self.lowest_sig_low

    def non_vectorised_apply(self):
        """Add levels as columns to pandas dataframe"""
        self.df["Sig_High"] = self.df.apply(
            self.high,
            axis=1,
            args=[self.df["Iday_High"], self.df["Day_Idx"]]
        )
        self.df["Sig_Low"] = self.df.apply(
            self.high,
            axis=1,
            args=[self.df["Iday_Low"], self.df["Day_Idx"]]
        )
        return self.df

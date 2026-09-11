from pandas import DataFrame, Series

class RSI():
    """Handle RSI calculations"""

    def __init__(self, df: DataFrame) -> None:
        self.df = df
        self.gain = []
        self.loss = []
        self.average_gain = []
        self.average_loss = []
        self.true_range = []

    def rsi(self, df: Series, close: Series, period: int = 16):
        """
        Returns the Relative Strength Index (RSI)
        """

        idx = int(df["Idx"])
        if idx > 0:
            change = df["Close"] - close.iloc[idx-1]
            self.gain.append(change if change > 0 else 0)
            self.loss.append(abs(change) if change < 0 else 0)
            # Calc Initial Average Gain/Loss
            if len(self.gain) == period:
                self.average_gain.append(sum(self.gain[-period:]) / period)
                self.average_loss.append(sum(self.loss[-period:]) / period)
            # Calc Smoothed Average (Gain|Loss)
            elif len(self.average_gain) > 0:
                # (Prev AG * (N-1) + Current Gain) / N
                self.average_gain.append(
                    (self.average_gain[-1] * (period-1) + self.gain[-1]) / period
                )
                # (Prev AL * (N-1) + Current Loss) / N
                self.average_loss.append(
                    (self.average_loss[-1] * (period-1) + self.loss[-1]) / period
                )
            # RSI value
            if len(self.average_gain) > 0:
                self.rs = self.average_gain[-1] / self.average_loss[-1]
                rsi = 100 - (100/(1+self.rs))
                return rsi

    def rsi_divergence(
            self, 
            df: Series, 
            rsi: Series, 
            high: Series, 
            low: Series
            ):
        """Returns if Bullish or Bearish RSI Divergence occurred"""
        idx = int(df["Idx"])
        offset = int(df["Iday_Idx"]) + 1
        start = idx - offset
        # max rsi
        rsi_max_ts = rsi.iloc[start:idx].nlargest(1).index
        rsi_max = rsi.loc[rsi_max_ts] # Series
        rsi_max_high = high.loc[rsi_max_ts] # Series
        # min rsi
        rsi_min_ts = rsi.iloc[start:idx].nsmallest(1).index
        rsi_min = rsi.loc[rsi_min_ts] # Series
        rsi_min_low = low.loc[rsi_min_ts] # Series
        # bearish divergence
        if rsi_max.empty is False:
            # removed for wider match: and df["High"] == df["Iday_High"] \
            if rsi_max.iloc[0] > 70 \
                and df["High"] > rsi_max_high.iloc[0] \
                and df["RSI"] < rsi_max.iloc[0]:
                return True
        # bullish divergence
        if rsi_min.empty is False:
            # removed for wider match: and df["Low"] == df["Iday_Low"] \
            if rsi_min.iloc[0] < 30 \
                and df["Low"] < rsi_min_low.iloc[0] \
                and df["RSI"] > rsi_min.iloc[0]:
                return True    

    def non_vectorised_apply(self):
                # Relative Strength Index
        self.df["RSI"] = \
            self.df.apply(self.rsi, axis=1, args=[self.df["Close"]]) 
        self.df["RSI_DVG"] = self.df.apply(
            self.rsi_divergence,
            axis=1,
            args=[self.df["RSI"], self.df["High"],self.df["Low"]]
        )
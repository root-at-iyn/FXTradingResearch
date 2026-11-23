from pandas import DataFrame, Series, Timedelta, DateOffset
import numpy as np
class SessionTimes():
    """Class to handle FX Session times
    
    tf_minutes: Sets the timeframe minutes used
    to calculate session times by intraday indexing
    """

    def __init__(
            self, 
            df: DataFrame, 
            hour_start_of_day: int = 17, 
            tf_minutes: int = 15
            ) -> None:
        self.df = df
        self.open = np.array(self.df["Open"])
        self.high = np.array(self.df["High"])
        self.low = np.array(self.df["Low"])
        self.close = np.array(self.df["Close"])
        self.daily_session_list = []
        self.tf_minutes = tf_minutes
        self.bars_per_hr = (60 / self.tf_minutes)
        self.hour_start_of_day = hour_start_of_day
        self.tyo_open = \
            (19 + 24 - self.hour_start_of_day) % 24 * self.bars_per_hr # 19:00
        self.ldn_open = \
            (2 + 24 - self.hour_start_of_day) % 24 * self.bars_per_hr # 02:00
        self.ny_open = \
            (7 + 24 - self.hour_start_of_day) % 24 * self.bars_per_hr # 07:00
        self.ny_close = 24 * self.bars_per_hr # 17:00
        self.start = 0
        self.tyo_high = 0.0
        self.tyo_low = 0.0
        self.ldn_high = 0.0
        self.ldn_low = 0.0
        self.ny_high = 0.0
        self.ny_low = 0.0
        self.mother_bar = None
        self.mb_high = None
        self.mb_low = None
        self.mb = None 
        self.mbh = []
        self.mbl = []
        self.session_low_bo = []
        self.session_low_bo_exit = []
        self.session_low_bo_fail = set()
        self.session_high_bo = []
        self.session_high_bo_exit = []
        self.session_high_bo_fail = set()
        self.session_bo_fail = []
        self.session_bo_exit = []
        self.session_bo_counter = []
        self.session_bo_counter_exit = []
        self.trade_direction = []
        self.bo_bias = 0
        self.session_bo_bias = []
        self.session_ubh = [] # unbroken highs
        self.session_ubl = [] # unbroken lows
        self.ubh_count = []
        self.ubl_count = []

    def daily_sessions(self, df: Series, iday_idx: Series):
        """Return a list of daily FX sessions between 17:15 and 16:45 EST"""
        idx = int(df["Idx"])
        if iday_idx[idx-1] == 95:
            self.start = idx 
        if iday_idx[idx] == 95:
            self.daily_session_list.append(self.df.iloc[self.start:idx+1])
        return self.daily_session_list
    
    def tokyo_high(self, df: Series):
        """Returns Tokyo Session High (Pre-London Open)
        Tokyo session starts at 19:00 EST 
        which is 2 hours after the start of the FX Day Open\n
        iday_idx is calulated by (60 minutes / tf_minutes) * (fx_open_hr - tyo_open_hr)
        """
        iday_idx = int(df["Iday_Idx"])
        if iday_idx == self.tyo_open:
            self.tyo_high = 0.0
        if iday_idx >= self.tyo_open and iday_idx < self.ldn_open:
            if df["High"] > self.tyo_high:
                self.tyo_high = df["High"]
        return self.tyo_high

    def tokyo_low(self, df: Series):
        """Returns Tokyo Session Low (Pre-London Open)"""
        iday_idx = int(df["Iday_Idx"])
        if iday_idx == self.tyo_open:
            self.tyo_low = 99999.0
        if iday_idx >= self.tyo_open and iday_idx < self.ldn_open:
            if df["Low"] < self.tyo_low:
                self.tyo_low = df["Low"]
        return self.tyo_low

    def london_high(self, df: Series):
        """Returns London Session High (Pre-New-York Open)
        """
        iday_idx = int(df["Iday_Idx"])
        if iday_idx == self.ldn_open:
            self.ldn_high = 0.0
        if iday_idx >= self.ldn_open and iday_idx < self.ny_open:
            if df["High"] > self.ldn_high:
                self.ldn_high = df["High"]
        return self.ldn_high

    def london_low(self, df: Series):
        """Returns London Session Low (Pre-New-York Open)"""
        iday_idx = int(df["Iday_Idx"])
        if iday_idx == self.ldn_open:
            self.ldn_low = 99999.0
        if iday_idx >= self.ldn_open and iday_idx < self.ny_open:
            if df["Low"] < self.ldn_low:
                self.ldn_low = df["Low"]
        return self.ldn_low

    def new_york_high(self, df: Series):
        """Returns New York Session High (Pre-FX-Close)
        """
        iday_idx = int(df["Iday_Idx"])
        if iday_idx == self.ny_open:
            self.ny_high = 0.0
        if iday_idx >= self.ny_open and iday_idx < self.ny_close:
            if df["High"] > self.ny_high:
                self.ny_high = df["High"]
        return self.ny_high

    def new_york_low(self, df: Series):
        """Returns New York Session Low (Pre-FX-Close)"""
        iday_idx = int(df["Iday_Idx"])
        if iday_idx == self.ny_open:
            self.ny_low = 99999.0
        if iday_idx >= self.ny_open and iday_idx < self.ny_close:
            if df["Low"] < self.ny_low:
                self.ny_low = df["Low"]
        return self.ny_low

    def inside_bar(
            self, 
            df: Series,
            ):
        """Return whether the open and close of the current bar
        is inside the high and low of the previous bar"""
        idx = int(df["Idx"])
        open_close_max = max([df["Open"],df["Close"]])
        open_close_min = min([df["Open"],df["Close"]])
        prev_high = self.high[idx-1]
        prev_low = self.low[idx-1]
        inside_bar = False
        #
        if self.mother_bar is None and open_close_max < prev_high and open_close_min > prev_low:
            self.mother_bar = int(idx-1)
            self.mb_high = self.high[self.mother_bar]
            self.mb_low = self.low[self.mother_bar]
            inside_bar = True
            self.mbh.append(self.mb_high)
            self.mbl.append(self.mb_low)
        elif self.mother_bar is not None and open_close_max < self.mb_high \
        and open_close_min > self.mb_low:
            inside_bar = True 
            self.mbh.append(self.mb_high)
            self.mbl.append(self.mb_low)
        else:
            self.mother_bar = None
            self.mb_high = None 
            self.mb_low = None
            self.mbh.append(0.0)
            self.mbl.append(0.0)
        return inside_bar
    
    def session_breakout(self, df: Series):
        """Return if price broke a session level        
        """
        idx = df["Idx"]
        bo = 0.0
        bo_exit = 0.0
        bo_failed = 0.0
        bo_counter = 0.0
        bo_counter_exit = 0.0
        direction = 0
        lows = [df["NY_Low"], df["LDN_Low"], df["TYO_Low"]]
        highs = [df["NY_High"], df["LDN_High"], df["TYO_High"]]

        if df["Iday_Idx"] == 1:
            self.bo_bias = 0
            low = min(lows)
            high = max(highs)
            if low not in self.session_low_bo \
            and low not in self.session_ubl:
                self.session_ubl.append(low)
            if high not in self.session_high_bo \
            and high not in self.session_ubh:
                self.session_ubh.append(high)
        
        lows.extend(self.session_ubl)
        highs.extend(self.session_ubh)

        # Session Low Breakout
        for i in lows:
            if i not in self.session_low_bo and i not in self.session_low_bo_fail:
                if self.close[idx-1] > i and self.close[idx] < i:
                    self.session_low_bo.append(i)
                    bo = i
                    self.session_low_bo_exit.append(self.high[idx])
                    bo_exit = self.high[idx]
                    direction = -1
                    self.bo_bias += -1
                    if i in self.session_ubl:
                        self.session_ubl.remove(i)
                        
        for i in range(len(self.session_low_bo_exit)):
            if self.session_low_bo[i] not in self.session_low_bo_fail:
                if self.close[idx-1] < self.session_low_bo_exit[i] \
                and self.close[idx] > self.session_low_bo_exit[i]:
                    self.session_low_bo_fail.add(self.session_low_bo[i])
                    bo_failed = self.session_low_bo[i]
                    bo_counter = self.session_low_bo_exit[i]
                    bo_counter_exit = self.low[idx]
                    direction = 1
                    self.bo_bias += 1


        # Session High Breakout
        for i in highs:
            if i not in self.session_high_bo and i not in self.session_high_bo_fail:
                if self.close[idx-1] < i and self.close[idx] > i:
                    self.session_high_bo.append(i)
                    bo = i
                    self.session_high_bo_exit.append(self.low[idx])
                    bo_exit = self.low[idx]
                    direction = 1
                    self.bo_bias += 1
                    if i in self.session_ubh:
                        self.session_ubh.remove(i)
        for i in range(len(self.session_high_bo_exit)):
            if self.session_high_bo[i] not in self.session_high_bo_fail:
                if self.close[idx-1] > self.session_high_bo_exit[i] \
                and self.close[idx] < self.session_high_bo_exit[i]:
                    self.session_high_bo_fail.add(self.session_high_bo[i])
                    bo_failed = self.session_high_bo[i]
                    bo_counter = self.session_high_bo_exit[i]
                    bo_counter_exit = self.high[idx]
                    direction = -1
                    self.bo_bias += -1
        self.session_bo_fail.append(bo_failed)
        self.session_bo_exit.append(bo_exit)
        self.session_bo_counter.append(bo_counter)
        self.session_bo_counter_exit.append(bo_counter_exit)
        self.trade_direction.append(direction)
        self.session_bo_bias.append(self.bo_bias)
        self.ubh_count.append(len(self.session_ubh))
        self.ubl_count.append(len(self.session_ubl)) 
        return bo


    def non_vectorised_apply(self):
        """Apply session related features to the dataframe using pandas apply"""
        # self.df.apply(self.daily_sessions, axis=1, args=[self.df["Iday_Idx"].to_numpy()])
        self.df["TYO_High"] = self.df.apply(self.tokyo_high, axis=1)
        self.df["TYO_Low"] = self.df.apply(self.tokyo_low, axis=1)
        self.df["LDN_High"] = self.df.apply(self.london_high, axis=1)
        self.df["LDN_Low"] = self.df.apply(self.london_low, axis=1)
        self.df["NY_High"] = self.df.apply(self.new_york_high, axis=1)
        self.df["NY_Low"] = self.df.apply(self.new_york_low, axis=1)
        self.df["Session_BO"] = self.df.apply(self.session_breakout, axis=1)
        self.df["BO_Exit"] = self.session_bo_exit
        self.df["BO_Fail"] = self.session_bo_fail
        self.df["Direction"] = self.trade_direction
        self.df["BO_Counter"] = self.session_bo_counter
        self.df["BO_Counter_Exit"] = self.session_bo_counter_exit
        self.df["BO_Bias"] = self.session_bo_bias


        self.df["PB_Up"] = 0 # Pin Bar Up
        self.df.loc[(self.df["Open_Pct_High"] < 0.50) &
                    (self.df["Close_Pct_High"] < 0.34), "PB_Up"] = 1
        self.df["ILR_0"] = 0
        self.df.loc[
            (self.df["PB_Up"] == 1) & 
            (self.df["Iday_Low"] < self.df["Iday_Low"].shift(1)) &
            (self.df["Close"] > self.df["Iday_Low"].shift(1)) &
            (self.df["Iday_Idx"] > 35) & (self.df["Iday_Idx"] < 88), "ILR_0"
            ] = 1
        
        self.df["ILR_1"] = 0
        self.df.loc[
            (self.df["Iday_LClose"].shift(1) < self.df["Iday_LClose"].shift(2)) &
            (self.df["Close"] > (self.df["Range"].shift(1) * 0.80) \
             + self.df["Low"].shift(1)) &
             (self.df["Close_Pct_High"] < 0.15) &
             (self.df["Iday_Idx"] > 31) &
             (self.df["Iday_Idx"] < 88), "ILR_1"
            ] = 1
        
        self.df["DChannel"] = 0 # descending channel
        self.df.loc[
            (self.df["Low"] < self.df["Low"].shift(1)) &
            (self.df["Close"] > self.df["Low"].shift(1)) &
            (self.df["Close"] < self.df["Close"].shift(1)) &
            (self.df["Close_Pct_High"] < 0.50) &
            (self.df["Low"].shift(1) < self.df["Low"].shift(2)) &
            (self.df["Close"].shift(1) > self.df["Low"].shift(2)) &
            (self.df["Close"].shift(1) < self.df["Close"].shift(2)) &
            (self.df["Close_Pct_High"].shift(1) < 0.50), "DChannel"
            ] = 1

        self.df["H_Rej"] = 0 # High Rejection
        self.df.loc[(self.df["UWick"] > self.df["Range"] * 0.5), "H_Rej"] = 1
        self.df["H_Rej_1"] = 0
        self.df.loc[
            (self.df["H_Rej"] == 1) &
            (self.df["Open_Pct_High"] > 0.5) &
            (self.df["Open_Pct_High"] < 0.75) &
            (self.df["Close_Pct_High"] > 0.80), "H_Rej_1"
            ] = 1
        self.df["H_Rej_2"] = 0
        self.df.loc[
            (self.df["H_Rej"] == 1) &
            (self.df["Open_Pct_High"] > 0.9) &
            (self.df["Close_Pct_High"] < 0.75), "H_Rej_2"
            ] = 1
        
        self.df["L_Rej"] = 0 # Low Rejection
        self.df.loc[(self.df["LWick"] > self.df["Range"] * 0.5), "L_Rej"] = 1

        self.df["TYO_H_Rej"] = 0 
        self.df.loc[
            (self.df["High"] > self.df["TYO_High"]) &
            (self.df["Close"] < self.df["TYO_High"]) &
            (self.df["High"] >= self.df["Iday_High"]) &
            (self.df["Iday_High"].shift(1) == self.df["TYO_High"]) &
            # ((self.df["H_Rej_1"] == 1) | (self.df["H_Rej_2"] == 1)) &
            (self.df["Iday_Idx"] >= self.ldn_open) &
            (self.df["Iday_Idx"] < self.ldn_open + 36), "TYO_H_Rej"
        ] = 1

        self.df["WRU"] = 0 # Wide Range Up
        self.df.loc[
            (self.df["Close"] > self.df["High"].shift(1)) &
            (self.df["Close"] > self.df["High"].shift(2)) &
            (self.df["Close"] > self.df["High"].shift(3)) &
            (self.df["Range"] > self.df["Range"].shift(1)) &
            (self.df["Range"] > self.df["Range"].shift(2)) &
            (self.df["Range"] > self.df["Range"].shift(3)), "WRU"
            ] = 1
        self.df["WRD"] = 0 # Wide Range Down
        self.df.loc[
            (self.df["Close"] < self.df["Low"].shift(1)) &
            (self.df["Close"] < self.df["Low"].shift(2)) &
            (self.df["Close"] < self.df["Low"].shift(3)) &
            (self.df["Range"] > self.df["Range"].shift(1)) &
            (self.df["Range"] > self.df["Range"].shift(2)) &
            (self.df["Range"] > self.df["Range"].shift(3)), "WRD"
            ] = 1
        
        self.df["WRR_D1"] = 0 # Wide Range Reversal Down 1 (Reverses in 1 bar)
        self.df.loc[
            (self.df["WRU"].shift(1) == 1) &
            (self.df["Close"] < self.df["Low"].shift(1)), "WRR_D1"
        ] = 1

        self.df["WRR_U1"] = 0 # Wide Range Reversal Down 1 (Reverses in 1 bar)
        self.df.loc[
            (self.df["WRD"].shift(1) == 1) &
            (self.df["Close"] > self.df["High"].shift(1)), "WRR_U1"
        ] = 1

        # self.df["IB"] = self.df.apply(self.inside_bar, axis=1)
        # self.df["MBH"] = self.mbh
        # self.df["MBL"] = self.mbl

        return self.df


# Will need to account for 3 pippettes (0.00003) when setting limit orders, to ensure order gets filled
# Lowest_Close / Highest_Close are often good places to take profit

# Breakout Types
    # Unconfirmed: when a level is broken but price has not closed beyond the extreme of the breakout candle
    # Confirmed: when another candle closes beyond the breakout extreme (high/low)
    # Reversal: when price reverses beyond the breakout candle body (or confirmation candle) within the next two bars
    # Failed: when breakout was confirmed but price reverses beyond the breakout candle (high/low)
    # False: when breakout is unconfirmed and price pushes beyond the breakout extreme, then closes back within the extreme 

# Breakout Rules
    # When price reverses beyond the breakout candle, use the extreme of the breakout candle as an entry
    # e.g. price reverses a (down) breakout, use the high of the down breakout as an entry
    # Only set limit orders to enter a breakout if the breakout is confirmed
    # Stop can be 1 ATR_4 beyond extreme of the intraday range (high/low), or 25% of the ADR (whichever is lower)
    # Do not trade a breakout retest if the level is further than 61.8% from the extreme (high/low) of the breakout swing
    # When price has stretched too far in the london session, in the new york session price will move back to the london breakout candle
    # If price reverses beyond the confirmation candle extreme, it can lead to a reversal

# Intraday Reversal
    # When price has a strong move up and makes an intraday high, 
    # and price within the next few bars reverses and closed beyond the low of the intraday high candle
    # place sell limit order at intraday high candle's low
    # need an additional filter to avoid days where it doesn't work as well

# Target Levels (Priority)
    # 1. Same Day Session Levels
    # 2. Previos Day Session Levels
    # 3. Next Daily High/Low nearest to current price
    # Closes seem to be more reliable than (highs/lows) as targets
# Review
    # 2024-05-02
from pandas import Series, DataFrame, DatetimeIndex, to_datetime, Timedelta, Timestamp, NaT
from datetime import time
from math import sqrt, atan, pi
import numpy as np



class Indicator():
    def __init__(self) -> None:
        self.sig_high = set()
        self.sig_low = set()
        self.true_range = []
        self.close_gt_sma = 0
        self.close_lt_sma = 0
        self.sma_not_crossed = 0
        # daily mother bar
        self.dmb_range_high = None 
        self.dmb_range_low = None
        self.dmb_range_open = None 
        self.dmb_range_close = None
        self.dmb_range_hclose = None
        self.dmb_range_lclose = None
        self.h_idx = None
        self.l_idx = None
        # level test
        self.support_tested = {}
        self.resistance_tested = {}
        # momentum
        self.bullish_momentum_count = 0
        self.bearish_momentum_count = 0
        # fx sessions
        self.today_fx_open = None
        self.tokyo_high = 0
        self.tokyo_low = 0
        self.london_high = 0
        self.london_low = 0
        self.new_york_high = 0
        self.new_york_low = 0
        # Session Breakout
        self.session_level_break = NaT
        self.session_level_break_h = 0
        self.session_level_break_l = 0
        self.session_breakout = 0
        self.session_level = 0
        self.session_breakout_timestamp = None 
        self.session_breakout_confirmed = False
        self.session_breakout_failed = False
     
    
   
        
        
        
    def sma_slope_v2(
            self, 
            df: Series, 
            sma: Series, 
            dynamic_lookback: Series,
            pipsize: int = 0.0001
            ):
        """Return the angle of a slope since the dynamic_lookback period
        
        `dynamic_lookback`: A series of incrementing integers
        """
        idx = int(df["Idx"])
        slope = self.sma_slope(df, sma, dynamic_lookback.iat[idx] ,pipsize=pipsize)
        return slope
    


    def velocity(self, df: Series, price_point: Series, period: int, pipsize: float):
        """Returns the velocity of price movement over time"""
        idx = int(df["Idx"])
        return ((price_point.iat[idx] - price_point.iat[idx-period])/pipsize) / (period+1)
    
    def momentum(
            self, 
            df: Series,
            sma: str,
            sma_slope: str,
            slope_angle: int,
            atr: Series,
            velocity: Series,
            high: Series,
            low: Series
            ):
        """Indicates whether price has bullish momentum or bearish momentum
        
        Return Values:
        - 1 = Bullish Momentum
        - -1 = Bearish Momentum
        - 0 = No Momentum
        """
        idx = int(df["Idx"])
        m = 0
        # Bullish Momentum
        if velocity.iat[idx] > (velocity.iat[idx-1]) \
        and (velocity.iat[idx] + velocity.iat[idx-1]) > 0 \
        and df["Range"] > atr.iat[idx] \
        and df["Close"] > df[sma] \
        and df[sma_slope] > (slope_angle * 0.5) \
        and df["Close"] > high.iat[idx-1] \
        and df["Close_Pct_High"] < 0.34:
            self.bullish_momentum_count = 0
            m = 1
            self.bullish_momentum_count += 1
        elif df["Close"] > df[sma] \
        and df[sma_slope] > slope_angle \
        and self.bullish_momentum_count > 0:
            m = 1
            self.bullish_momentum_count += 1
        # Bearish Momentum
        elif (velocity.iat[idx] < velocity.iat[idx-1]) \
        and (velocity.iat[idx] + velocity.iat[idx-1]) < 0 \
        and df["Range"] > atr.iat[idx] \
        and df["Close"] < df[sma] \
        and df[sma_slope] < (-slope_angle * 0.5) \
        and df["Close"] < low.iat[idx-1] \
        and df["Close_Pct_High"] > 0.66:
            self.bearish_momentum_count = 0
            m = -1
            self.bearish_momentum_count += 1
        elif df["Close"] < df[sma] \
        and df[sma_slope] < -slope_angle \
        and self.bearish_momentum_count > 0:
            m = -1
            self.bearish_momentum_count += 1
        else:
            m = 0
            self.bullish_momentum_count = 0
            self.bearish_momentum_count = 0
        return m
    
    def volatility_spike(self, df: Series, atr: Series, atr_multiplier: int = 2):
        """Return whether price volatility has spiked"""
        idx = int(df["Idx"])
        if atr.iloc[idx] > (atr.iloc[idx-1] * atr_multiplier):
            return True
        else:
            return False
        
    def deviation_spike(
            self, 
            df: Series, 
            atr: Series, 
            high_pct_sma: Series, 
            low_pct_sma: Series,
            bar_range: Series
            ):
        """Return where the current bar's high or low 
        has a sudden extreme deviation away from the SMA"""
        idx = df["Idx"]
        deviation_spike = 0
        # Deviation Spike Up
        if high_pct_sma.iat[idx] > 0.09 \
        and df["Close_Pct_SMA"] > 0.075 \
        and df["Close_Pct_High"] < 0.34 \
        and df["Close"] > df["BB_Upper_16_2"] \
        and df["Range"] > atr.iat[idx] * 1.5:
            deviation_spike = 1
        # Deviation Spike Down
        elif low_pct_sma.iat[idx] > 0.09 \
        and df["Close_Pct_SMA"] > 0.075 \
        and df["Close_Pct_High"] > 0.66 \
        and df["Close"] < df["BB_Lower_16_2"] \
        and df["Range"] > atr.iat[idx] * 1.5:
            deviation_spike = -1
        else:
            deviation_spike = 0
        return deviation_spike

        
    def slope_diff(self, df: Series, slope: Series):
        """Returns the SMA Slope change"""
        idx = df["Idx"]
        return (slope.iloc[idx] - slope.iloc[idx-1])
        
    def slope_dvg(self, df: Series, slope: Series, slope_sma: Series):
        "Returns whether the slope and slope_sma are diverging"
        idx = int(df["Idx"])
        if slope.iloc[idx-1] < -45 and slope_sma.iloc[idx-1] < -45 \
        and df["Slope_CHG"] > 22.5:
            return 1
        elif slope.iloc[idx-1] > 45 and slope_sma.iloc[idx-1] > 45 \
        and df["Slope_CHG"] < -22.5:
            return -1
        else:
            return 0
        
    
    def levels(self, df: Series, col_names: list[str]):
        """Returns a list of price levels"""
        price_levels = [df[col] for col in col_names]
        return price_levels
    
    def level_retracement(
            self, 
            df: Series, 
            high: Series, 
            low: Series,
            reference_high_idx: Series,
            reference_low_idx: Series

            ):
        """Return the percentage price retraced from Iday_High and Iday_Low"""
        idx = int(df["Idx"])
        max_retrace_from_high = 0
        retrace_from_high = 0
        max_retrace_from_low = 0
        retrace_from_low = 0
        ref_high_idx = None
        ref_low_at_high_idx = None
        ref_low_idx = None
        ref_high_at_low_idx = None

        # Only set ref idx if value not NaN
        if reference_high_idx.iat[idx] > -1:
            ref_high_idx = int(reference_high_idx.iat[idx])
        if ref_high_idx and reference_low_idx.iat[ref_high_idx] > -1:
            ref_low_at_high_idx = int(reference_low_idx.iat[ref_high_idx])
        if reference_low_idx.iat[idx] > -1:
            ref_low_idx = int(reference_low_idx.iat[idx])
        if ref_low_idx and reference_high_idx.iat[ref_low_idx] > -1:
            ref_high_at_low_idx = int(reference_high_idx.iat[ref_low_idx])

        # Only calc if all idx refs are not NaN
        if ref_low_idx is not None and ref_high_idx is not None \
            and ref_high_at_low_idx is not None and ref_low_at_high_idx is not None:
            h_window =  high.iloc[ref_low_idx+1:idx+1]
            l_window =  low.iloc[ref_high_idx+1:idx+1]
            
            if h_window.max() > 0:
                max_retrace_from_low = (h_window.max() - low.iat[ref_low_idx]) / (high.iat[ref_high_at_low_idx] - low.iat[ref_low_idx])
                retrace_from_low = (high.iat[idx] - low.iat[ref_low_idx]) / (high.iat[ref_high_at_low_idx] - low.iat[ref_low_idx])

            if l_window.min() > 0:
                max_retrace_from_high = (high.iat[ref_high_idx] - l_window.min()) / (high.iat[ref_high_idx] - low.iat[ref_low_at_high_idx])
                retrace_from_high = (high.iat[ref_high_idx] - low.iat[idx]) / (high.iat[ref_high_idx] - low.iat[ref_low_at_high_idx])
        return max_retrace_from_high, retrace_from_high, max_retrace_from_low, retrace_from_low
    
    def level_tested(
            self, 
            df: Series, 
            levels: Series, 
            open: Series, 
            high: Series, 
            low: Series, 
            close: Series,
            pct: int = 0.05
            ):
        """Returns if a price `level` was tested

        Levels: a list of price levels to check
        """
        idx = int(df["Idx"])
        s_test = False
        s_level = 0
        s_test_count = 0
        r_test = False
        r_level = 0
        r_test_count = 0
        min_distance = df["Iday_Range"] * pct

        if df["Iday_Idx"] == 0:
            self.support_tested = {}
            self.resistance_tested = {}
        # Two-bar Bullish Rejection
        if idx > 0 and levels.empty is False:
            for level in levels.iat[idx]:
                if open.iat[idx-1] > level and close.iat[idx-1] < level \
                and open.iat[idx] < level and close.iat[idx] > level:
                    if level not in self.support_tested.keys():
                        self.support_tested[level] = 0
                    self.support_tested[level] += 1
                    s_test = True
                    s_level = level
                    s_test_count = self.support_tested[level]
                    break
            # Single-bar Bullish Rejection
                if open.iat[idx] > level and low.iat[idx] < (level + min_distance) \
                and close.iat[idx] > level:
                    if level not in self.support_tested.keys():
                        self.support_tested[level] = 0
                    self.support_tested[level] += 1
                    s_test = True
                    s_level = level
                    s_test_count = self.support_tested[level]
                    break
            # Two-bar Bearish Rejection
                if open.iat[idx-1] < level and close.iat[idx-1] > level \
                and open.iat[idx] > level and close.iat[idx] < level:
                    if level not in self.resistance_tested.keys():
                        self.resistance_tested[level] = 0
                    self.resistance_tested[level] +=1
                    r_test = True
                    r_level = level
                    r_test_count = self.resistance_tested[level]
                    break
            # Single-bar Bearish Rejection
                if open.iat[idx] < level and high.iat[idx] > (level - min_distance) \
                and close.iat[idx] < level:
                    if level not in self.resistance_tested.keys():
                        self.resistance_tested[level] = 0
                    self.resistance_tested[level] +=1
                    r_test = True
                    r_level = level
                    r_test_count = self.resistance_tested[level]
                    break

        # return data
        return s_test, s_level, s_test_count, r_test, r_level, r_test_count, min_distance
    
    def fx_session_breakout(
        self, 
        df: Series,
        open: Series, 
        high: Series,
        low: Series,
        close: Series,
        body: Series
        ):
        """Return if price broke out from a session level
        
        start: The string name of an FX Session key, e.g. `LDN_Open`
        end: The string name of an FX Session key, e.g. `NY_Close`
        """
        idx = df["Idx"]
        current_time = df.name
        session_start = None
        session_end = None
        session_high = None
        session_low = None
        td = Timedelta(minutes=15)
        # Session Window
        if current_time >= df["Session"]["TYO_Open"] \
        and current_time < df["Session"]["LDN_Open"]:
            session_start = df["Session"]["TYO_Open"]
            session_end = df["Session"]["LDN_Open"]
            session_high = df["NY_High"]
            session_low = df["NY_Low"]
        if current_time >= df["Session"]["LDN_Open"] \
        and current_time < df["Session"]["NY_Open"]:
            session_start = df["Session"]["LDN_Open"]
            session_end = df["Session"]["NY_Open"]
            session_high = df["TYO_High"]
            session_low = df["TYO_Low"]
        if current_time >= df["Session"]["NY_Open"] \
        and current_time < (df["Session"]["NY_Close"] + td):
            session_start = df["Session"]["NY_Open"]
            session_end = df["Session"]["NY_Close"] + td
            session_high = df["LDN_High"]
            session_low = df["LDN_Low"]
        # Current FX Session
        if session_start is not None:
            if current_time >= session_start \
            and current_time < session_end:
                if df.name == session_start:
                    self.session_level_break = NaT
                    self.session_level_break_h = 0
                    self.session_level_break_l = 0
                    self.session_breakout = 0
                    self.session_level = 0
                    self.session_breakout_timestamp = None 
                    self.session_breakout_confirmed = False
                    self.session_breakout_failed = False
                # Bullish BO
                if close.iat[idx-1] <= session_high \
                and close.iat[idx] > session_high:
                    if self.session_level_break_h != session_high:
                        self.session_level_break = current_time
                        self.session_level_break_h = session_high
                        self.session_level = self.session_level_break_h
                        self.session_breakout = 2
                    if body.iat[idx] > 2 * body.iat[idx-1] \
                    and df["Range"] > df["ATR4"] * 1.5:
                        if self.session_breakout != 1:
                            self.session_breakout = 1
                            self.session_level = session_high
                            self.session_breakout_timestamp = current_time
                            self.session_breakout_confirmed = False
                            self.session_breakout_failed = False
                if self.session_breakout == 1:
                    # Bullish BO Confirmed 
                    if self.session_breakout_confirmed is False \
                    and self.session_breakout_failed is False \
                    and df["Close"] > high.loc[self.session_breakout_timestamp]:
                        self.session_breakout_confirmed = True
                    # Bullish BO Failed
                    if self.session_breakout_failed is False \
                    and df["Close"] < session_high \
                    and df["Close"] < open.loc[self.session_breakout_timestamp]:
                        self.session_breakout_failed = True
                # Bearish BO
                if close.iat[idx-1] >= session_low \
                and close.iat[idx] < session_low:
                    if self.session_level_break_l != session_low:
                        self.session_level_break = current_time
                        self.session_level_break_l = session_low
                        self.session_level = self.session_level_break_l
                        self.session_breakout = -2
                    if body.iat[idx] > 2 * body.iat[idx-1] \
                    and df["Range"] > df["ATR4"] * 1.5:
                        if self.session_breakout != -1:
                            self.session_breakout = -1
                            self.session_level = session_low
                            self.session_breakout_timestamp = current_time
                            self.session_breakout_confirmed = False
                            self.session_breakout_failed = False
                if self.session_breakout == -1:
                    # Bearish BO Confirmed
                    if self.session_breakout_confirmed is False \
                    and self.session_breakout_failed is False \
                    and df["Close"] < low.loc[self.session_breakout_timestamp]:
                        self.session_breakout_confirmed = True
                    # Bearish BO Failed
                    if self.session_breakout_failed is False \
                    and df["Close"] > session_low \
                    and df["Close"] > open.loc[self.session_breakout_timestamp]:
                        self.session_breakout_failed = True

        return \
        self.session_level_break, \
        self.session_breakout, self.session_level, \
        self.session_breakout_timestamp, \
        self.session_breakout_confirmed, \
        self.session_breakout_failed 

    def daily_inside_bar(
            self, 
            df: Series, 
            yday_high: Series, 
            yday_low: Series,
            yday_open: Series,
            yday_close: Series,
            yday_hclose: Series,
            yday_lclose: Series,
            iday_idx: Series,
            iday_high: Series,
            iday_low: Series
            ):
        """Return index of daily trading range"""
        inside_day = False
        idx = int(df["Idx"])
        if df["Day_Idx"] > 0 and df["Iday_Idx"] == 0:
            yday_open_close_max = max([df["Yday_Close"],df["Yday_Open"]])
            yday_open_close_min = min([df["Yday_Close"],df["Yday_Open"]])
            if self.dmb_range_high is None and self.dmb_range_low is None:
                # Store Daily Mother Bar range and key levels
                self.dmb_range_high = yday_high.iloc[idx-1]
                self.dmb_range_low = yday_low.iloc[idx-1]
                self.dmb_range_open = yday_open.iloc[idx-1]
                self.dmb_range_close = yday_close.iloc[idx-1]
                self.dmb_range_hclose = yday_hclose.iloc[idx-1]
                self.dmb_range_lclose = yday_lclose.iloc[idx-1]
                
                # Use Iday Index to go 2 days back to Mother Bar day
                yday_end_iday_idx = int(iday_idx.iat[idx-1])
                yday_2_end_iday_idx = iday_idx.iat[(int(idx-2-yday_end_iday_idx))]
                yday_2_start_idx = int(idx - 2 - yday_2_end_iday_idx - yday_end_iday_idx)
                yday_2_end_idx = int(yday_2_start_idx + yday_2_end_iday_idx)
                # Get highs for the day
                h_window = iday_high.iloc[yday_2_start_idx: yday_2_end_idx]
                # Get copy of np array with iday indexes for max high in the session 
                dmbh_iday_idx_arr = np.where(h_window == h_window.max())[0].copy()
                # Get index of max high first occurence 
                self.h_idx = int(yday_2_start_idx + dmbh_iday_idx_arr[0])
                
                l_window = iday_low.iloc[yday_2_start_idx:yday_2_end_idx]
                dmbl_iday_idx_arr = np.where(l_window == l_window.min())[0].copy()
                self.l_idx = int(yday_2_start_idx + dmbl_iday_idx_arr[0])

            if self.dmb_range_high is not None and self.dmb_range_low is not None\
                and yday_open_close_max < self.dmb_range_high and yday_open_close_min > self.dmb_range_low:
                # If yday open and close within previous days high and low, then yday is an inside bar
                pass
            else:
                self.dmb_range_high = None 
                self.dmb_range_low = None
                self.dmb_range_open = None
                self.dmb_range_close = None
                self.dmb_range_hclose = None
                self.dmb_range_lclose = None
                self.h_idx = None
                self.l_idx = None
        if self.dmb_range_high is not None and self.dmb_range_low is not None:
            inside_day = True

        return inside_day, self.h_idx, self.dmb_range_high, self.l_idx, self.dmb_range_low

       
           

class Pattern():
    """Class for custom chart patterns"""
    def __init__(
            self, 
            open: Series, high: Series, low: Series, close: Series, 
            range: Series, body: Series
            ) -> None:
        self.open = open
        self.high = high
        self.low = low 
        self.close = close
        self.range = range
        self.body = body
        self.mother_bar = None
        self.mb_high = None
        self.mb_low = None

    def current_bar(self, df: Series):
        return 1 if df["Close"] > df["Open"] else \
                -1 if df["Close"] < df["Open"] else 0

    def hammer(self, df: Series):
        """Returns a boolean on whether a hammer candlestick pattern occured"""

        if self.current_bar(df) == 1:
            if (df["LWick"] >= (df["Body"] * 2)) \
                and df["Body"] > df["UWick"]:
                return True
        elif self.current_bar(df) == -1:
            if (df["LWick"] >= (df["Body"] * 2)) \
                and df["Body"] > df["UWick"]:
                return True
    def bullish_pinbar(self, df: Series):
        """Returns a boolean on whether a bullish pin bar pattern occured"""
        if (df["LWick"] >= (df["Body"] * 2)) \
        and df["Close_Pct_High"] < 0.45:
            return True
        else:
            False
        
    def bearish_pinbar(self, df: Series):
        """Returns a boolean on whether a bearish pin bar pattern occured"""
        if (df["UWick"] >= (df["Body"] * 2)) \
        and df["Close_Pct_High"] > 0.55:
            return True
        else:
            False
    
    def shooting_star(self, df: Series):
        """Returns a boolean on whether a shooting star pattern occured"""
        if  df["UWick"] >= 2 * df["Body"]:
            if self.current_bar(df) == -1: 
                if df["Body"] >= df["LWick"]:
                    return True
            elif self.current_bar(df) == 1:
                if df["Body"] >= df["LWick"]:
                    return True
            
    def bullish_engulfing(self, df: Series):
        """Returns a boolean on whether a bullish engulfing pattern occured"""
        if self.current_bar(df) == 1 and df["Range"] > df["ATR"]:
            idx = int(df["Idx"])
            if idx > 0:
                if self.close.iloc[idx-1] < self.open.iloc[idx-1] \
                and df["Open"] <= self.close.iloc[idx-1] \
                and df["Close"] >= self.open.iloc[idx-1] \
                and df["High"] > self.high.iloc[idx-1] \
                and df["Low"] < self.low.iloc[idx-1]:
                    return True
                
    def bearish_engulfing(self, df: Series):
        """Returns a boolean on whether a bearish engulfing pattern occured"""
        if self.current_bar(df) == -1 and df["Range"] > df["ATR"]:
            idx = int(df["Idx"])
            if idx > 0:
                if self.close.iloc[idx-1] > self.open.iloc[idx-1] \
                and df["Open"] >= self.close.iloc[idx-1] \
                and df["Close"] <= self.open.iloc[idx-1] \
                and df["High"] > self.high.iloc[idx-1] \
                and df["Low"] < self.low.iloc[idx-1]:
                    return True
                
    def dark_cloud_cover(self, df: Series):
        """Returns a boolean on whether a dark cloud cover pattern occured"""
        idx = int(df["Idx"])
        if idx > 0:
            prev_close = self.close.iloc[idx-1]
            prev_open = self.open.iloc[idx-1]
            prev_high = self.high.iloc[idx-1]
            prev_body = prev_close - prev_open
            if self.current_bar(df) == -1 and df["Range"] > df["ATR"]:
                if prev_close > prev_open \
                and df["Open"] > prev_high \
                and df["Close"] <= (prev_close - (0.5 * prev_body)):
                    return True
                elif prev_close > prev_open \
                and df["High"] > prev_high \
                and df["Close"] <= (prev_close - (0.5 * prev_body)) \
                and df["Close"] >= prev_open \
                and df["Body"] > df["LWick"]:
                    return True

    def piercing(self, df: Series):
        """Returns a boolean on whether a piercing pattern occured"""
        idx = int(df["Idx"])
        if idx > 0:
            prev_close = self.close.iloc[idx-1]
            prev_open = self.open.iloc[idx-1]
            prev_low = self.low.iloc[idx-1]
            prev_body = abs(prev_close - prev_open)
            if self.current_bar(df) == 1 and df["Range"] > df["ATR"]:
                if prev_close < prev_open \
                and df["Open"] < prev_low \
                and df["Close"] >= (prev_open - (0.5 * prev_body)):
                    return True
                elif prev_close < prev_open \
                and df["Low"] < prev_low \
                and df["Close"] < prev_open \
                and df["Close"] >= (prev_open - (0.5 * prev_body)) \
                and df["Body"] > df["UWick"]:
                    return True
                

    def bearish_bb_reversal_c1(
            self,
            df: Series,
            bbu: Series,
            ):
        """
        Bearish BBR Case 1 (Classic BB Reversal)
        - Previous close above upper band 
        - Current close below upper band
        - Close above top 20% of the candle range
        """
        idx = int(df["Idx"])
        # base signal conditions
        if self.close.iloc[idx-1] > self.open.iloc[idx-1] \
        and df["Close"] < df["BB_Upper_16_2"]:
            # prev close above BBU 
            # current close below BBU near candle lows
            if self.close.iloc[idx-1] > bbu.iloc[idx-1]:
                if df["Close_Pct_High"] > 0.66:
                    return True
                elif self.close.iloc[idx-1] - df["Close"] / \
                self.body.iloc[idx-1] > 0.80:
                    return True
                


    def bullish_bb_reversal_c1(
            self,
            df: Series,
            bbl: Series,
            ):
        """
        Bullish BBR Case 1 (Classic BB Reversal)
        - Previous close under lower band 
        - Current close above lower band
        - Close above top 20% of the candle range
        """
        idx = int(df["Idx"])
        # base signal conditions
        if self.close.iloc[idx-1] < self.open.iloc[idx-1] \
        and df["Close"] > df["BB_Lower_16_2"]:
            # prev open below BBL and close above BBL and candle highs
            if self.close.iloc[idx-1] < bbl.iloc[idx-1]:
                if df["Close_Pct_High"] < 0.34:
                    return True
                elif df["Close"] - self.close.iloc[idx-1] /\
                self.body.iloc[idx-1] > 0.80:
                    return True
                


    def intraday_low_reversal(self, df: Series):
        """
        Returns a boolean on whether price failed to close below the 
        lowest significant intraday low
        """

        idx = int(df["Idx"])
        if idx > 0:
            if df["Low"] < df["Sig_Low"] \
            and df["Close"] > df["Sig_Low"] \
            and df["Low"] == df["Iday_Low"]:
                return True

    def intraday_high_reversal(self, df: Series):
        """
        Returns a boolean on whether price failed to close above the highest
        significant high
        """

        idx = int(df["Idx"])
        if idx > 0:
            if df["High"] > df["Sig_High"] \
            and df["Close"] < df["Sig_High"] \
            and df["High"] == df["Iday_High"]:
                return True
            


        
    def trend_continuation(self, 
        df: Series
        ):
        """
        Continuation of bullish trend from SMA support

        #### Trading Conditions
        - TP = 1:1 (ATR) R/R SMA16
        """
        bullish_trend_continuation = False
        bearish_trend_continuation = False
        up_slope = 11.25
        down_slope = -11.25
        idx = int(df["Idx"])
        # Uptrend or Consolidation
        # Bullish SMA Pullback
        if df["Close"] < df["BB_Upper_16_2"]:
            if self.current_bar(df) == 1:
                if df["Open"] < df["SMA16"] \
                and df["Close"] > df["SMA16"] \
                and df["Close_Pct_High"] < 0.34 \
                and df["SMA16_Slope"] > up_slope:
                    bullish_trend_continuation = True
                if df["Open"] < df["SMA32"] \
                and df["Close"] > df["SMA32"] \
                and df["Close_Pct_High"] < 0.34 \
                and df["SMA32_Slope"] > up_slope:
                    bullish_trend_continuation = True
        # Downtrend or Consolidation
        # Bearish SMA Pullback
        if df["Close"] > df["BB_Lower_16_2"]:
            if self.current_bar(df) == -1:
                if df["Open"] > df["SMA16"] \
                and df["Close"] < df["SMA16"] \
                and df["Close_Pct_High"] > 0.66 \
                and df["SMA16_Slope"] < down_slope:
                    bearish_trend_continuation = True
                if df["Open"] > df["SMA32"] \
                and df["Close"] < df["SMA32"] \
                and df["Close_Pct_High"] > 0.66 \
                and df["SMA32_Slope"] < down_slope:
                    bearish_trend_continuation = True

        # return data
        return bullish_trend_continuation, bearish_trend_continuation
    

    
    def inside_bar(
            self, 
            df: Series,
            ):
        """Return whether the open and close of the current bar
        is inside the high and low of the previous bar"""
        idx = int(df["Idx"])
        open_close_max = max([df["Open"],df["Close"]])
        open_close_min = min([df["Open"],df["Close"]])
        prev_high = self.high.iloc[idx-1]
        prev_low = self.low.iloc[idx-1]
        inside_bar = False
        #
        if self.mother_bar is None and open_close_max < prev_high and open_close_min > prev_low:
            self.mother_bar = int(idx-1)
            self.mb_high = self.high.iloc[self.mother_bar]
            self.mb_low = self.low.iloc[self.mother_bar]
            inside_bar = True
        elif self.mother_bar is not None and open_close_max < self.mb_high \
        and open_close_min > self.mb_low:
            inside_bar = True 
        else:
            self.mother_bar = None
            self.mb_high = None 
            self.mb_low = None
        #
        return inside_bar, self.mother_bar, self.mb_high, self.mb_low


                       

    def bullish_momentum(
            self, 
            df: Series,
            atr: Series,
            close_gt_sma: str,
            period: int
            ):
            """
            Returns if price is rapidly increasing above the average price
            """
            idx = int(df["Idx"])
            open_close_max = max([df["Open"],df["Close"]])
            open_close_min = min([df["Open"],df["Close"]])
            prev_high = self.high.iloc[idx-1]
            prev_low = self.low.iloc[idx-1]
            if df["Momentum"] == 1 \
            and open_close_max < prev_high \
            and open_close_min > prev_low:
                if atr.iloc[idx] > atr.iloc[idx-1]:
                    return True
                elif df[close_gt_sma] >= period:
                    return True
            
    def bearish_momentum(
            self, 
            df: Series,
            atr: Series,
            close_lt_sma: str,
            period: int
            ):
            """
            Returns if price is rapidly decreasing below the average price
            """
            idx = int(df["Idx"])
            open_close_max = max([df["Open"],df["Close"]])
            open_close_min = min([df["Open"],df["Close"]])
            prev_high = self.high.iloc[idx-1]
            prev_low = self.low.iloc[idx-1]
            if df["Momentum"] == -1 \
            and open_close_max <= prev_high \
            and open_close_min >= prev_low:
                if atr.iloc[idx] > atr.iloc[idx-1]:
                    return True
                elif df[close_lt_sma] >= period:
                    return True

    
    def extreme_momentum_v2(
            self,
            df:Series
            ):
        """Return whether there is extreme price momentum"""
        idx = int(df["Idx"])
        BOD_idx = idx - df["Iday_Idx"] # beginning of day
        yday_close = self.close.iloc[BOD_idx-1]

        bullish_extreme_momentum_v2 = False 
        bearish_extreme_momentum_v2 = False 
        bbu_gap = (df["Close"] - df["BB_Upper_16_2"])
        bbl_gap = (df["BB_Lower_16_2"] - df["Close"])
        
        # BullishMomemntum
        if df["Close"] > df["Yday_High"] \
        and df["SMA4_Slope"] > 45:
            if df["Low"] < df["SMA4"] \
            and df["Close"] > df["SMA4"] \
            and df["Range"] < self.range.iloc[idx-1] * 2:
                if bbu_gap > 0:
                    if bbl_gap / df["ATR4"] < 0.33:
                        bullish_extreme_momentum_v2 = True
                else:
                    bullish_extreme_momentum_v2 = True
        # BearishMomentum
        if df["Close"] < df["Yday_Low"] \
        and df["SMA4_Slope"] < -45:
            if df["High"] > df["SMA4"] \
            and df["Close"] < df["SMA4"] \
            and df["Range"] < self.range.iloc[idx-1] * 2:
                if bbl_gap > 0:
                    if bbl_gap / df["ATR4"] < 0.33:
                        bearish_extreme_momentum_v2 = True
                else:
                    bearish_extreme_momentum_v2 = True
        # return tuple
        return bullish_extreme_momentum_v2, bearish_extreme_momentum_v2

    def bullish_pullback(
            self, 
            df: Series, 
            fast_sma: Series,
            fast_sma_slope: str ,
            slow_sma: Series,
            slow_sma_slope: str,
            slope_trend: str = "Trend_16_32"
            ):
        """Pullback prior to move high in uptrend"""
        idx = int(df["Idx"])
        if df[slope_trend] == 1:
            if self.close.iloc[idx-1] > fast_sma.iloc[idx-1] \
            and self.close.iloc[idx] < fast_sma.iloc[idx] \
            and df[fast_sma_slope] >= 22.5:
                return True
            if self.close.iloc[idx-1] > slow_sma.iloc[idx-1] \
            and self.close.iloc[idx] < slow_sma.iloc[idx] \
            and df[slow_sma_slope] >= 22.5:
                return True

    def bearish_pullback(
            self, 
            df: Series,
            fast_sma: Series,
            fast_sma_slope: str ,
            slow_sma: Series,
            slow_sma_slope: str,
            slope_trend: str = "Trend_16_32"
            ):
        """Pullback prior to move lower in downtrend"""
        idx = int(df["Idx"])
        if df[slope_trend] == -1:
            if self.close.iloc[idx-1] < fast_sma.iloc[idx-1] \
            and self.close.iloc[idx] > fast_sma.iloc[idx] \
            and df[fast_sma_slope] <= -22.5:
                return True
            if self.close.iloc[idx-1] < slow_sma.iloc[idx-1] \
            and self.close.iloc[idx] > slow_sma.iloc[idx] \
            and df[slow_sma_slope] <= -22.5:
                return True

    def iday_range_breakout(self, df: Series, ib: Series, mbh: Series, mbl: Series):
        """Return if price broke out from an intraday range"""
        idx = int(df["Idx"])
        bullish_range_bo = False 
        bearish_range_bo = False
        if ib.iat[idx-1] == True and ib.iat[idx] == False \
        and self.range.iat[idx] > (mbh.iat[idx-1] - mbl.iat[idx-1]) * 1.5 \
        and self.range.iat[idx] > df["ATR4"]:
            if self.close.iat[idx] > mbh.iat[idx-1] \
            and df["Close_Pct_High"] < 0.34:
                bullish_range_bo = True
            if self.close.iat[idx] < mbl.iat[idx-1] \
            and df["Close_Pct_High"] > 0.66:
                bearish_range_bo = True
        return bullish_range_bo, bearish_range_bo
    
    def session_level_break_signal(self, df: Series, slb: Series):
        idx = df["Idx"]
        if slb.iat[idx] is not NaT \
        and slb.iat[idx] != slb.iat[idx-1] \
        and slb.iat[idx] != df["SBO_TS"]:
            return True
        else:
            return False
    
    def session_breakout_signal(self, df: Series, sbo_ts: Series):
        idx = df["Idx"]
        if sbo_ts.iat[idx] is not None \
        and sbo_ts.iat[idx] > sbo_ts.iat[idx-1]:
            return True
        if sbo_ts.iat[idx-1] is NaT \
        and sbo_ts.iat[idx] is not NaT:
            return True
        else:
            return False

    def session_breakout_failed_signal(self, df: Series, sbo_failed: Series):
        idx = df["Idx"]
        if sbo_failed.iat[idx-1] == False \
        and sbo_failed.iat[idx] == True:
            return True
        else:
            return False
        
    def session_false_breakout_reversal(self, df: Series, slb_signal: Series):
        """Return whether false breakout has become a reversal signal"""
        idx = df["Idx"]
        if slb_signal.iat[idx-1] == True:
            # bullish reversal
            if self.close.iat[idx-1] < df["SBO_Level"] \
            and self.close.iat[idx] > self.open.iat[idx-1]:
                return 1
            elif self.close.iat[idx-1] > df["SBO_Level"] \
            and self.close.iat[idx] < self.open.iat[idx-1]:
                return -1
            else:
                return 0
        elif df["SLB"] is not NaT and df["SBO_TS"] is NaT:
            # bullish
            if self.open.iat[idx] < df["SBO_Level"] \
            and df["SBO"] == -2 \
            and df["Bull_BBR_C1"] == True:
                return 1
            # bearish
            elif self.open.iat[idx] > df["SBO_Level"] \
            and df["SBO"] == 2 \
            and df["Bear_BBR_C1"]:
                return -1
            else:
                return 0
        else:
            return 0
        
    # Breakout Strategy
        # Market order at close
        # Stop beyond the extreme of breakout candle
        # exit when price closes back into SMA8
        # exit if breakout turns into bollinger band reversal
        # exit if price closes back into session level
        # If entering breakout on pullback, then target is 61.8 fib

    # Session Break Strategy
        # limit order at previous session high if trend is down
        # limit order at previous low if trend is up
        # target
        # if session level if far away, could use "candle range breakout" setup instead
        # bollinger band reversal more likely after level break that is not a valid breakout
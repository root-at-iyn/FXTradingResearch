# Strategy

## Overview

The strategy uses a combination of breakout and reversal techniques, with targets based on session and daily high/lows.

The sessions are broken up into three periods of time (EST):
1. **Tokyo**: 19:00 - 01:59
2. **London**: 02:00 - 06:59
3. **New York**: 07:00 - 16:00

Each day the high and low of each session is drawn to mark off the key levels. Daily levels are also drawn upto 2 Daily ATRs (14) in both directions from current price. The breakout trades are **only** taken at key levels. Reversal trades are preferred at key levels, but also can take place within time windows that have a high probability of changing the price direction such as:
- 2am - (London FX Open)
- 3am - (London Stock Market Open)
- 7am - (New York FX Open)
- 8am - (US Bond Market Open)
- 8:15am - 10am (US Economic Data release)
- 9:30am -  US Equities Open / Futures Pit Open
- 11am - WMR Fix / London FX Close
- 7am - Tokyo Stock Market Open 
- 8:45pm - JGB Bond Market Open

There are no restrictions on entering positions before economic data releases. Backtests show that the setups tend to take place before data releases, and can be risk controlled with stops (accounting for slippage).

## Reversals

The following must be true:
- Price is at a session level or previous day's High/Low
- There is a clear rejection of the level with a Pinbar or Engulfing pattern
- If not at the level, the rejection must come within one of the key times and complete within two 15 minute candles.

### Size
- Intitial size is set to 500K 
- If stop loss is larger than acceptable risk, size down to expected risk percentage.


## Color codes 

- Grey lines (102,102,102) - Key Daily levels, e.g. Daily Highs/Lows
- Orange lines (204,153,0) - Asia Session High/Lows (19:00 - 01:59 EST)
- Green lines (0,240,0) - London Session High/Lows (02:00 - 06:59 EST)
- Cyan lines (0,204,204) - New York Session High/Lows (07:00 - 16:59 EST)
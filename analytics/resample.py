# analytics/resample.py

"""
Resampling & OHLC Aggregation Engine
-----------------------------------
Converts raw tick data into fixed-interval candlesticks
with OHLC + volume aggregation.

Supported timeframes:
- Seconds: 1s, 5s, 10s, 30s
- Minutes: 1min, 5min

Why OHLC:
- Standard market representation
- Required for charting and technical analysis
- Stable input for statistical models
"""

import pandas as pd


class Resampler:
    """
    Resamples tick-level trade data into OHLCV candlesticks.
    """

    SUPPORTED_TIMEFRAMES = {
        "1s": "1s",
        "5s": "5s",
        "10s": "10s",
        "30s": "30s",
        "1min": "1min",
        "5min": "5min",
    }


    def __init__(self, tick_df: pd.DataFrame):
        """
        Parameters
        ----------
        tick_df : pandas.DataFrame
            Raw tick data with columns:
            ['timestamp', 'price', 'size']
        """
        self.df = tick_df.copy()

        if not self.df.empty:
            self.df["timestamp"] = pd.to_datetime(self.df["timestamp"])
            self.df.set_index("timestamp", inplace=True)
            self.df.sort_index(inplace=True)

    def resample_ohlc(self, timeframe: str) -> pd.DataFrame:
        """
        Resample tick data into OHLCV bars.

        Parameters
        ----------
        timeframe : str
            One of: 1s, 5s, 10s, 30s, 1min, 5min

        Returns
        -------
        pandas.DataFrame
            OHLCV candlesticks with columns:
            ['open', 'high', 'low', 'close', 'volume']
        """
        if timeframe not in self.SUPPORTED_TIMEFRAMES:
            raise ValueError(
                f"Unsupported timeframe '{timeframe}'. "
                f"Supported: {list(self.SUPPORTED_TIMEFRAMES.keys())}"
            )

        if self.df.empty:
            return pd.DataFrame(
                columns=["open", "high", "low", "close", "volume"]
            )

        rule = self.SUPPORTED_TIMEFRAMES[timeframe]

        ohlc = self.df["price"].resample(rule).ohlc()
        volume = self.df["size"].resample(rule).sum()

        ohlc["volume"] = volume

        # Drop intervals with no trades
        ohlc.dropna(inplace=True)

        return ohlc

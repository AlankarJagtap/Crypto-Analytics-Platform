# analytics/zscore.py

"""
Rolling Z-Score Computation
---------------------------
Normalizes a spread series using rolling mean and standard deviation.

z_t = (spread_t - mean_t) / std_t

This is the primary signal used in mean-reversion strategies.
"""

import pandas as pd
import numpy as np


class ZScoreCalculator:
    """
    Computes rolling z-score for a given time series.
    """

    def __init__(self, series: pd.Series, window: int):
        """
        Parameters
        ----------
        series : pd.Series
            Input series (typically spread)
        window : int
            Rolling window size
        """
        self.series = series
        self.window = window

        if window <= 5:
            raise ValueError("Rolling window too small for z-score")

    def compute(self) -> pd.Series:
        """
        Compute rolling z-score.

        Returns
        -------
        pd.Series
            Z-score time series
        """
        rolling_mean = self.series.rolling(window=self.window).mean()
        rolling_std = self.series.rolling(window=self.window).std()

        # Prevent division by zero
        rolling_std = rolling_std.replace(0, np.nan)

        zscore = (self.series - rolling_mean) / rolling_std
        zscore.name = "zscore"

        return zscore.fillna(0)

    @staticmethod
    def generate_alerts(zscore: pd.Series, threshold: float = 2.0) -> pd.Series:
        """
        Generate alert signals based on z-score threshold.

        Parameters
        ----------
        zscore : pd.Series
            Z-score series
        threshold : float
            Absolute threshold for alert

        Returns
        -------
        pd.Series
            Boolean alert series
        """
        alerts = zscore.abs() >= threshold
        alerts.name = "alert"
        return alerts

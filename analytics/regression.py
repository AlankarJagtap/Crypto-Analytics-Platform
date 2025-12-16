# analytics/regression.py

"""
Rolling OLS Regression & Spread Computation
-------------------------------------------
Computes a rolling hedge ratio (beta) between two assets
using Ordinary Least Squares (OLS), and derives the spread.

This is the foundation of pairs trading and statistical arbitrage.
"""

import pandas as pd
import numpy as np
import statsmodels.api as sm


class RollingOLS:
    """
    Rolling Ordinary Least Squares regression.

    Models:
        price_A = alpha + beta * price_B
    """

    def __init__(
        self,
        series_a: pd.Series,
        series_b: pd.Series,
        window: int,
    ):
        """
        Parameters
        ----------
        series_a : pd.Series
            Dependent variable (e.g., BTC close prices)
        series_b : pd.Series
            Independent variable (e.g., ETH close prices)
        window : int
            Rolling window size (number of bars)
        """
        self.a = series_a
        self.b = series_b
        self.window = window

        self._validate_inputs()

    def _validate_inputs(self):
        if len(self.a) != len(self.b):
            raise ValueError("Input series must have same length")

        if self.window <= 5:
            raise ValueError("Rolling window too small for regression")

    def compute_hedge_ratio(self) -> pd.Series:
        """
        Compute rolling hedge ratio (beta).

        Returns
        -------
        pd.Series
            Time series of beta values
        """
        betas = []

        for i in range(len(self.a)):
            if i < self.window:
                betas.append(np.nan)
                continue

            y = self.a.iloc[i - self.window : i]
            x = self.b.iloc[i - self.window : i]

            # Add intercept
            x = sm.add_constant(x)

            model = sm.OLS(y, x)
            result = model.fit()

            beta = result.params.iloc[1]  # coefficient of series_b
            betas.append(beta)

        return pd.Series(betas, index=self.a.index, name="hedge_ratio")

    def compute_spread(self, hedge_ratio: pd.Series) -> pd.Series:
        """
        Compute spread using rolling hedge ratio.

        spread_t = price_A_t - beta_t * price_B_t
        """
        spread = self.a - hedge_ratio * self.b
        spread.name = "spread"
        return spread

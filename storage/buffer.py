# storage/buffer.py

"""
Tick Data Buffer
----------------
This module stores raw tick data coming from WebSocket streams.
It is intentionally kept simple (in-memory) for clarity and speed.

Each tick has the structure:
{
    "symbol": str,
    "timestamp": pandas.Timestamp,
    "price": float,
    "size": float
}
"""

from collections import defaultdict
from threading import Lock
import pandas as pd


class TickBuffer:
    """
    Thread-safe in-memory buffer for tick data.
    Data is stored per symbol as a Pandas DataFrame.
    """

    def __init__(self):
        self._data = defaultdict(list)
        self._lock = Lock()

    def add_tick(self, symbol: str, timestamp, price: float, size: float):
        """
        Add a single tick to the buffer.

        Parameters
        ----------
        symbol : str
            Trading symbol (e.g., BTCUSDT)
        timestamp : pandas.Timestamp
            Trade timestamp
        price : float
            Trade price
        size : float
            Trade quantity
        """
        with self._lock:
            self._data[symbol].append({
                "timestamp": timestamp,
                "price": price,
                "size": size
            })

    def get_ticks(self, symbol: str) -> pd.DataFrame:
        """
        Retrieve all ticks for a given symbol as a DataFrame.
        """
        with self._lock:
            if symbol not in self._data:
                return pd.DataFrame(columns=["timestamp", "price", "size"])

            return pd.DataFrame(self._data[symbol])

    def get_symbols(self):
        """
        List all symbols currently in the buffer.
        """
        with self._lock:
            return list(self._data.keys())

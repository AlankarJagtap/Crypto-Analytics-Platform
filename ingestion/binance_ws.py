# ingestion/binance_ws.py

"""
Binance WebSocket Ingestion
---------------------------
Connects to Binance Futures WebSocket and streams live trade ticks.

Each incoming trade message is normalized and stored in the TickBuffer.

Reference:
https://binance-docs.github.io/apidocs/futures/en/#trade-streams
"""

import asyncio
import json
import websockets
import pandas as pd
from typing import List

from storage.buffer import TickBuffer


class BinanceWebSocketClient:
    """
    WebSocket client for Binance Futures trade streams.
    """

    BASE_URL = "wss://fstream.binance.com/ws"

    def __init__(self, symbols: List[str], buffer: TickBuffer):
        """
        Parameters
        ----------
        symbols : List[str]
            List of symbols to subscribe to (e.g., ["btcusdt", "ethusdt"])
        buffer : TickBuffer
            Shared buffer to store incoming ticks
        """
        self.symbols = [s.lower() for s in symbols]
        self.buffer = buffer

    async def _handle_symbol(self, symbol: str):
        """
        Handle WebSocket connection for a single symbol.
        """
        url = f"{self.BASE_URL}/{symbol}@trade"

        while True:
            try:
                async with websockets.connect(url) as ws:
                    print(f"[CONNECTED] {symbol}")

                    async for message in ws:
                        data = json.loads(message)

                        # Only process trade events
                        if data.get("e") != "trade":
                            continue

                        # Normalize tick
                        timestamp = pd.to_datetime(data["T"], unit="ms")
                        price = float(data["p"])
                        size = float(data["q"])

                        self.buffer.add_tick(
                            symbol=data["s"],
                            timestamp=timestamp,
                            price=price,
                            size=size
                        )

            except Exception as e:
                print(f"[ERROR] {symbol}: {e}")
                print("[RECONNECTING] in 2 seconds...")
                await asyncio.sleep(2)

    async def run(self):
        """
        Start WebSocket clients for all symbols.
        """
        tasks = [
            asyncio.create_task(self._handle_symbol(symbol))
            for symbol in self.symbols
        ]
        await asyncio.gather(*tasks)

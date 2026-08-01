"""
market_data_client.py

Fetches OHLCV data using two providers depending on the exchange:
- Twelve Data for US/global markets (free tier covers these well)
- Yahoo Finance (via yfinance) for NSE/BSE Indian equities, since
  Twelve Data's free tier paywalls Indian market data behind a paid plan.

Both paths return the same DataFrame shape (indexed by date, columns:
open, high, low, close, volume), so nothing downstream needs to know
which provider actually served the data.
"""

import requests
import pandas as pd
import yfinance as yf
from typing import Optional
from core.config import MARKET_DATA_API_KEY

BASE_URL = "https://api.twelvedata.com/time_series"

# Yahoo Finance ticker suffixes for Indian exchanges
YFINANCE_SUFFIX = {"NSE": ".NS", "BSE": ".BO"}


class MarketDataClient:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or MARKET_DATA_API_KEY

    def get_daily_ohlcv(self, symbol: str, output_size: int = 250, exchange: str = None) -> pd.DataFrame:
        """
        Routes to Yahoo Finance for NSE/BSE symbols (free, unpaywalled
        Indian market data), Twelve Data otherwise.
        """
        if exchange and exchange.upper() in YFINANCE_SUFFIX:
            return self._get_from_yfinance(symbol, exchange.upper(), output_size)
        return self._get_from_twelvedata(symbol, output_size, exchange)

    def _get_from_twelvedata(self, symbol: str, output_size: int, exchange: str = None) -> pd.DataFrame:
        params = {
            "symbol": symbol,
            "interval": "1day",
            "outputsize": output_size,
            "apikey": self.api_key,
        }
        if exchange:
            params["exchange"] = exchange

        response = requests.get(BASE_URL, params=params, timeout=15)
        response.raise_for_status()
        payload = response.json()

        if payload.get("status") == "error":
            raise ValueError(f"Twelve Data API error for '{symbol}': {payload.get('message')}")

        values = payload.get("values")
        if not values:
            raise ValueError(f"No data returned for symbol '{symbol}'")

        df = pd.DataFrame(values)
        df["datetime"] = pd.to_datetime(df["datetime"])
        df = df.set_index("datetime").sort_index()

        for col in ["open", "high", "low", "close", "volume"]:
            df[col] = pd.to_numeric(df[col])

        return df[["open", "high", "low", "close", "volume"]]

    def _get_from_yfinance(self, symbol: str, exchange: str, output_size: int) -> pd.DataFrame:
        suffix = YFINANCE_SUFFIX[exchange]
        yf_symbol = f"{symbol}{suffix}"

        ticker = yf.Ticker(yf_symbol)
        # Fetch a generous period and trim to output_size afterward - yfinance
        # doesn't take a simple "N most recent bars" param like Twelve Data does.
        hist = ticker.history(period="2y")

        if hist.empty:
            raise ValueError(f"No data returned for symbol '{yf_symbol}' from Yahoo Finance")

        hist = hist.rename(columns={
            "Open": "open", "High": "high", "Low": "low",
            "Close": "close", "Volume": "volume",
        })
        hist.index = hist.index.tz_localize(None)  # drop timezone for consistency
        hist.index.name = "datetime"

        df = hist[["open", "high", "low", "close", "volume"]].sort_index()
        return df.tail(output_size)

    def search_symbol(self, query: str, limit: int = 8) -> list:
        """
        Looks up matching ticker symbols for a partial company name or
        symbol, using Twelve Data's symbol search endpoint. Used to power
        the frontend autocomplete so users don't need to already know
        exact tickers. This works for Indian symbols too, even though the
        actual price DATA for them comes from Yahoo Finance instead.
        """
        search_url = "https://api.twelvedata.com/symbol_search"
        params = {"symbol": query, "outputsize": limit, "apikey": self.api_key}

        response = requests.get(search_url, params=params, timeout=10)
        response.raise_for_status()
        payload = response.json()

        results = payload.get("data", [])
        return [
            {
                "symbol": r.get("symbol"),
                "instrument_name": r.get("instrument_name"),
                "exchange": r.get("exchange"),
                "country": r.get("country"),
            }
            for r in results
        ]
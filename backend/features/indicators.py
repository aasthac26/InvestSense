"""
indicators.py

Calculates technical indicators (RSI, MACD, Bollinger Bands) from OHLCV
data. These become the feature set fed into the Isolation Forest anomaly
detector - not just decorative chart overlays, but the actual model inputs.
"""

import pandas as pd
import numpy as np


def calculate_rsi(df: pd.DataFrame, period: int = 14) -> pd.Series:
    """
    Relative Strength Index - momentum oscillator (0-100). Values above 70
    typically indicate overbought conditions, below 30 oversold.
    """
    delta = df["close"].diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)

    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi


def calculate_macd(df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
    """
    MACD (Moving Average Convergence Divergence) - trend-following momentum
    indicator. Returns macd_line, signal_line, and histogram (macd - signal).
    """
    ema_fast = df["close"].ewm(span=fast, adjust=False).mean()
    ema_slow = df["close"].ewm(span=slow, adjust=False).mean()

    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line

    return pd.DataFrame({
        "macd_line": macd_line,
        "signal_line": signal_line,
        "macd_histogram": histogram,
    })


def calculate_bollinger_bands(df: pd.DataFrame, period: int = 20, num_std: float = 2.0) -> pd.DataFrame:
    """
    Bollinger Bands - volatility bands around a moving average. Price
    touching/breaking the bands often signals unusual volatility, which is
    exactly the kind of signal we want to feed into anomaly detection.
    """
    sma = df["close"].rolling(window=period).mean()
    std = df["close"].rolling(window=period).std()

    upper_band = sma + (num_std * std)
    lower_band = sma - (num_std * std)

    # %B: where price sits within the bands (0 = lower band, 1 = upper band).
    # This normalized value is more useful as a model feature than raw price.
    percent_b = (df["close"] - lower_band) / (upper_band - lower_band)

    return pd.DataFrame({
        "bb_upper": upper_band,
        "bb_lower": lower_band,
        "bb_sma": sma,
        "bb_percent_b": percent_b,
    })


def build_feature_set(df: pd.DataFrame) -> pd.DataFrame:
    features = pd.DataFrame(index=df.index)
    features["rsi"] = calculate_rsi(df)
    macd = calculate_macd(df)
    features["macd_histogram"] = macd["macd_histogram"]
    bollinger = calculate_bollinger_bands(df)
    features["bb_percent_b"] = bollinger["bb_percent_b"]
    features["daily_return"] = df["close"].pct_change()
    features["volume_change"] = df["volume"].pct_change()

    # Real market data (especially thinner-volume symbols) can produce
    # division-by-zero results (e.g. zero-volume days, flat RSI periods
    # with no losses) that show up as +/-inf rather than NaN. Replace
    # those with NaN so dropna() actually catches them - otherwise
    # Isolation Forest crashes on infinite values downstream.
    features = features.replace([float("inf"), float("-inf")], pd.NA)
    features = features.dropna()
    return features
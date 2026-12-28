"""Strict OHLCV ingestion and validation."""
from __future__ import annotations

from pathlib import Path
import pandas as pd

REQUIRED = ("open", "high", "low", "close", "volume")


def validate_ohlcv(frame: pd.DataFrame) -> pd.DataFrame:
    """Return a validated UTC-indexed copy; reject duplicates and malformed candles."""
    if not isinstance(frame, pd.DataFrame) or frame.empty:
        raise ValueError("OHLCV input must be a non-empty DataFrame")
    data = frame.copy()
    if "timestamp" in data.columns:
        data = data.set_index("timestamp")
    elif not isinstance(data.index, pd.DatetimeIndex):
        raise ValueError("Provide a timestamp column or a DatetimeIndex")
    data.columns = [str(c).lower() for c in data.columns]
    missing = [c for c in REQUIRED if c not in data.columns]
    if missing:
        raise ValueError(f"Missing OHLCV columns: {missing}")
    idx = pd.to_datetime(data.index, utc=True, errors="coerce")
    if idx.isna().any():
        raise ValueError("Invalid timestamp detected")
    if idx.has_duplicates:
        raise ValueError("Duplicate candle timestamps detected")
    if not idx.is_monotonic_increasing:
        raise ValueError("Candles must already be ordered oldest to newest")
    data.index = idx
    data = data.loc[:, list(REQUIRED)].apply(pd.to_numeric, errors="coerce")
    if data.isna().any().any():
        raise ValueError("OHLCV contains null or non-numeric values")
    if (data["volume"] < 0).any():
        raise ValueError("Volume cannot be negative")
    invalid = ((data["high"] < data["low"]) |
               (data["high"] < data[["open", "close"]].max(axis=1)) |
               (data["low"] > data[["open", "close"]].min(axis=1)))
    if invalid.any():
        raise ValueError("Inconsistent OHLC candle detected")
    data.index.name = "timestamp"
    return data.astype(float)


def load_csv(path: str | Path) -> pd.DataFrame:
    """Load a CSV using the repository's strict OHLCV contract."""
    return validate_ohlcv(pd.read_csv(path))

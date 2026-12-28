"""Causal ICT-inspired feature extraction for closed M5 candles."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .data import validate_ohlcv


def build_ict_features(candles: pd.DataFrame, swing_left: int = 3, swing_right: int = 3,
                       liquidity_lookback: int = 20, displacement_window: int = 20,
                       displacement_multiple: float = 1.5) -> pd.DataFrame:
    """Build causal features. Pivots appear on confirmation bars, never retroactively."""
    if min(swing_left, swing_right, liquidity_lookback, displacement_window) < 1:
        raise ValueError("Window sizes must be positive")
    if displacement_multiple <= 0:
        raise ValueError("displacement_multiple must be positive")
    x = validate_ohlcv(candles)
    out = pd.DataFrame(index=x.index)
    high, low = x.high, x.low
    body = (x.close - x.open).abs()
    candle_range = (high - low).replace(0, np.nan)
    out["body_fraction"] = (body / candle_range).fillna(0.0)
    out["range"] = candle_range.fillna(0.0)

    pivot_high = pd.Series(False, index=x.index)
    pivot_low = pd.Series(False, index=x.index)
    confirmed_high_level = pd.Series(np.nan, index=x.index, dtype=float)
    confirmed_low_level = pd.Series(np.nan, index=x.index, dtype=float)
    for confirm in range(swing_left + swing_right, len(x)):
        pivot = confirm - swing_right
        left_h, right_h = high.iloc[pivot - swing_left:pivot], high.iloc[pivot + 1:confirm + 1]
        left_l, right_l = low.iloc[pivot - swing_left:pivot], low.iloc[pivot + 1:confirm + 1]
        is_high = high.iloc[pivot] > max(left_h.max(), right_h.max())
        is_low = low.iloc[pivot] < min(left_l.min(), right_l.min())
        pivot_high.iloc[confirm], pivot_low.iloc[confirm] = is_high, is_low
        if is_high:
            confirmed_high_level.iloc[confirm] = high.iloc[pivot]
        if is_low:
            confirmed_low_level.iloc[confirm] = low.iloc[pivot]
    out["swing_high_confirmed"] = pivot_high
    out["swing_low_confirmed"] = pivot_low

    prior_high = high.shift(1).rolling(liquidity_lookback, min_periods=liquidity_lookback).max()
    prior_low = low.shift(1).rolling(liquidity_lookback, min_periods=liquidity_lookback).min()
    out["prior_liquidity_high"] = prior_high
    out["prior_liquidity_low"] = prior_low
    out["buy_side_sweep"] = (high > prior_high) & (x.close < prior_high)
    out["sell_side_sweep"] = (low < prior_low) & (x.close > prior_low)

    out["bullish_fvg"] = low > high.shift(2)
    out["bearish_fvg"] = high < low.shift(2)
    out["bullish_fvg_top"] = low.where(out["bullish_fvg"])
    out["bullish_fvg_bottom"] = high.shift(2).where(out["bullish_fvg"])
    out["bearish_fvg_top"] = low.shift(2).where(out["bearish_fvg"])
    out["bearish_fvg_bottom"] = high.where(out["bearish_fvg"])

    median_range = candle_range.shift(1).rolling(displacement_window,
        min_periods=displacement_window).median()
    displacement = candle_range >= median_range * displacement_multiple
    out["bullish_displacement"] = displacement & (x.close > x.open) & (out.body_fraction >= 0.6)
    out["bearish_displacement"] = displacement & (x.close < x.open) & (out.body_fraction >= 0.6)

    last_pivot_high = confirmed_high_level.ffill().shift(1)
    last_pivot_low = confirmed_low_level.ffill().shift(1)
    out["bullish_mss"] = (x.close > last_pivot_high) & out["bullish_displacement"]
    out["bearish_mss"] = (x.close < last_pivot_low) & out["bearish_displacement"]
    return out

"""Transparent ICT confluence gate for M5 research signals."""
from __future__ import annotations

from dataclasses import asdict
from .stochastic import BetaPosterior


def evaluate_latest_setup(features, long_posterior: BetaPosterior,
                          short_posterior: BetaPosterior, min_observations: int = 30,
                          probability_threshold: float = 0.58) -> dict:
    """Evaluate only the latest closed candle and return BUY/SELL/WAIT, never an order."""
    if features is None or features.empty:
        raise ValueError("ICT features are empty")
    if min_observations < 1 or not 0.5 < probability_threshold < 1:
        raise ValueError("Invalid decision thresholds")
    row = features.iloc[-1]
    recent = features.tail(3)
    long_checks = {
        "sell_side_liquidity_sweep_recent": bool(recent["sell_side_sweep"].fillna(False).any()),
        "bullish_displacement": bool(recent["bullish_displacement"].fillna(False).any()),
        "bullish_mss": bool(recent["bullish_mss"].fillna(False).any()),
        "bullish_fvg_recent": bool(recent["bullish_fvg"].fillna(False).any()),
    }
    short_checks = {
        "buy_side_liquidity_sweep_recent": bool(recent["buy_side_sweep"].fillna(False).any()),
        "bearish_displacement": bool(recent["bearish_displacement"].fillna(False).any()),
        "bearish_mss": bool(recent["bearish_mss"].fillna(False).any()),
        "bearish_fvg_recent": bool(recent["bearish_fvg"].fillna(False).any()),
    }
    enough = (long_posterior.observations >= min_observations and
              short_posterior.observations >= min_observations)
    long_ok = all(long_checks.values()) and long_posterior.mean >= probability_threshold
    short_ok = all(short_checks.values()) and short_posterior.mean >= probability_threshold
    if not enough:
        side, reason = "WAIT", "insufficient_completed_setup_samples"
    elif long_ok and not short_ok:
        side, reason = "BUY_CANDIDATE", "ICT_long_confluence_and_posterior_threshold"
    elif short_ok and not long_ok:
        side, reason = "SELL_CANDIDATE", "ICT_short_confluence_and_posterior_threshold"
    else:
        side, reason = "WAIT", "confluence_or_probability_not_satisfied"
    return {
        "timestamp": str(features.index[-1]), "decision": side, "reason": reason,
        "long_checks": long_checks, "short_checks": short_checks,
        "long_posterior": asdict(long_posterior),
        "short_posterior": asdict(short_posterior),
        "latest_close_only": True,
    }

import numpy as np
import pandas as pd
import pytest

from quantum_trade.data import validate_ohlcv
from quantum_trade.ict import build_ict_features
from quantum_trade.stochastic import beta_binomial_posterior, markov_transition_matrix, monte_carlo_r_multiples
from quantum_trade.quantum_walk import quantum_stochastic_walk


def sample_frame(n=80):
    idx = pd.date_range("2025-01-01", periods=n, freq="5min", tz="UTC")
    close = 100 + np.sin(np.arange(n) / 4) + np.arange(n) * 0.02
    open_ = np.r_[close[0], close[:-1]]
    high = np.maximum(open_, close) + 0.2
    low = np.minimum(open_, close) - 0.2
    return pd.DataFrame({"timestamp": idx, "open": open_, "high": high,
                         "low": low, "close": close, "volume": 100.0})


def test_ohlcv_validation_returns_utc_index():
    data = validate_ohlcv(sample_frame())
    assert str(data.index.tz) == "UTC"
    assert len(data) == 80


def test_ohlcv_rejects_duplicate_timestamps():
    data = sample_frame()
    data.loc[1, "timestamp"] = data.loc[0, "timestamp"]
    with pytest.raises(ValueError, match="Duplicate"):
        validate_ohlcv(data)


def test_beta_binomial_posterior():
    posterior = beta_binomial_posterior(7, 3)
    assert posterior.observations == 10
    assert posterior.mean == pytest.approx(0.6666666667)
    low, high = posterior.interval(draws=5000)
    assert 0 < low < high < 1


def test_markov_rows_sum_to_one():
    matrix = markov_transition_matrix([0, 1, 1, 0, 1], n_states=2)
    assert np.allclose(matrix.sum(axis=1), 1.0)
    assert np.all(matrix > 0)


def test_monte_carlo_is_reproducible():
    a = monte_carlo_r_multiples([1.0, -1.0, 2.0], simulations=200, seed=42)
    b = monte_carlo_r_multiples([1.0, -1.0, 2.0], simulations=200, seed=42)
    assert a == b
    assert a["expectancy_r"] == pytest.approx(2 / 3)


def test_quantum_stochastic_walk_returns_distribution():
    p = np.array([[0.8, 0.2], [0.3, 0.7]])
    result = quantum_stochastic_walk(p, coherence=0.4, duration=0.5)
    assert result.shape == (2,)
    assert np.all(result >= 0)
    assert result.sum() == pytest.approx(1.0)


def test_quantum_walk_rejects_non_stochastic_matrix():
    with pytest.raises(ValueError, match="row-stochastic"):
        quantum_stochastic_walk(np.array([[1.0, 1.0], [0.0, 1.0]]))


def test_ict_features_are_prefix_causal():
    full = sample_frame(80)
    prefix = full.iloc[:55].copy()
    full_features = build_ict_features(full)
    prefix_features = build_ict_features(prefix)
    pd.testing.assert_frame_equal(full_features.iloc[:55], prefix_features)


def test_ohlcv_requires_explicit_timestamps():
    data = sample_frame().drop(columns=["timestamp"])
    with pytest.raises(ValueError, match="timestamp column"):
        validate_ohlcv(data)

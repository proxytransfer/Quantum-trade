import numpy as np
import pandas as pd

from quantum_trade.quantum_classifier import (
    make_quantum_circuit, quantum_up_probability, build_training_data,
)


def test_three_qubit_circuit_is_valid_and_probability_bounded():
    features = np.array([0.2, -0.4, 0.8])
    theta = np.zeros(6)
    circuit = make_quantum_circuit(features, theta)
    assert circuit.num_qubits == 3
    probability = quantum_up_probability(features, theta)
    assert 0.0 <= probability <= 1.0


def test_training_data_uses_next_candle_labels():
    n = 80
    close = 100.0 + np.cumsum(np.sin(np.arange(n) * 0.7) * 0.2 + 0.03)
    frame = pd.DataFrame({
        "timestamp": pd.date_range("2026-01-01", periods=n, freq="5min", tz="UTC"),
        "open": close - 0.02,
        "high": close + 0.1,
        "low": close - 0.1,
        "close": close,
        "volume": np.full(n, 100.0),
    })
    x, y = build_training_data(frame)
    assert x.shape == (n - 21, 3)
    assert y.shape == (n - 21,)
    assert set(np.unique(y)).issubset({0.0, 1.0})
    assert np.isfinite(x).all()

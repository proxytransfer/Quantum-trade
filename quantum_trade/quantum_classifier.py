"""Small variational quantum classifier for M5 direction.

The circuit is executed by Qiskit's exact statevector simulator. It is a genuine
parameterized quantum circuit, simulated classically; no QPU or quantum speedup
is claimed. Training labels use only the next *completed* candle.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from .data import validate_ohlcv


N_QUBITS = 3
N_PARAMS = 6


def _features_from_returns(returns: np.ndarray) -> np.ndarray:
    """Map trailing returns to three bounded phase-encoding angles."""
    r = np.asarray(returns, dtype=float)
    if r.shape != (20,) or not np.isfinite(r).all():
        raise ValueError("Exactly 20 finite trailing returns are required")
    scale = float(np.std(r, ddof=1))
    if scale <= 1e-12:
        scale = 1e-12
    short = np.sum(r[-2:]) / (scale * np.sqrt(2.0))
    medium = np.sum(r[-5:]) / (scale * np.sqrt(5.0))
    vol_ratio = np.std(r[-5:], ddof=1) / scale - 1.0
    raw = np.array([short, medium, vol_ratio], dtype=float)
    return np.pi * np.tanh(raw / 2.0)


def make_quantum_circuit(features: np.ndarray, theta: np.ndarray) -> QuantumCircuit:
    """Three-qubit angle-encoded variational circuit with an entangled readout."""
    x = np.asarray(features, dtype=float)
    params = np.asarray(theta, dtype=float)
    if x.shape != (N_QUBITS,) or params.shape != (N_PARAMS,):
        raise ValueError("Expected 3 feature angles and 6 variational parameters")
    qc = QuantumCircuit(N_QUBITS)
    for q in range(N_QUBITS):
        qc.ry(float(x[q]), q)
        qc.rz(float(x[q]) * 0.5, q)
    qc.cx(0, 1)
    qc.cx(1, 2)
    qc.cx(2, 0)
    for q in range(N_QUBITS):
        qc.ry(float(params[2 * q]), q)
        qc.rz(float(params[2 * q + 1]), q)
    qc.cx(0, 1)
    qc.cx(1, 2)
    return qc


def quantum_up_probability(features: np.ndarray, theta: np.ndarray) -> float:
    """Exact simulated probability that readout qubit 2 is measured as |1>."""
    state = Statevector.from_instruction(make_quantum_circuit(features, theta))
    probabilities = state.probabilities(qargs=[2])
    return float(np.clip(probabilities[1], 0.0, 1.0))


def build_training_data(candles: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Create causal feature/label pairs from closed OHLCV candles."""
    data = validate_ohlcv(candles)
    closes = data["close"].to_numpy(dtype=float)
    if len(closes) < 24:
        raise ValueError("At least 24 closed candles are required")
    returns = np.diff(np.log(closes))
    xs, ys = [], []
    # Feature at candle t uses returns ending at t; label is t -> t+1.
    for t in range(20, len(closes) - 1):
        trailing = returns[t - 20:t]
        xs.append(_features_from_returns(trailing))
        ys.append(float(closes[t + 1] > closes[t]))
    return np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)


def latest_features(candles: pd.DataFrame) -> np.ndarray:
    """Features for the latest closed candle; excludes the still-forming candle upstream."""
    data = validate_ohlcv(candles)
    closes = data["close"].to_numpy(dtype=float)
    if len(closes) < 21:
        raise ValueError("At least 21 closed candles are required")
    returns = np.diff(np.log(closes))
    return _features_from_returns(returns[-20:])


@dataclass
class QuantumM5Model:
    theta: list[float]
    trained_samples: int
    validation_accuracy: float
    validation_brier: float
    version: str = "vqc-3q-1layer"

    def predict_proba(self, features: np.ndarray) -> float:
        return quantum_up_probability(features, np.asarray(self.theta, dtype=float))

    def save(self, path: str | Path) -> None:
        payload = {
            "version": self.version,
            "theta": self.theta,
            "trained_samples": self.trained_samples,
            "validation_accuracy": self.validation_accuracy,
            "validation_brier": self.validation_brier,
        }
        Path(path).write_text(json.dumps(payload, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "QuantumM5Model":
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        if payload.get("version") != "vqc-3q-1layer":
            raise ValueError("Unsupported quantum model version")
        return cls(**payload)


def train_quantum_model(candles: pd.DataFrame, seed: int = 17,
                        maxiter: int = 45, train_limit: int = 160) -> QuantumM5Model:
    """Train a compact VQC on an early chronological segment; validate on the tail."""
    x, y = build_training_data(candles)
    split = int(len(y) * 0.8)
    x_train, y_train = x[:split], y[:split]
    x_valid, y_valid = x[split:], y[split:]
    if len(x_train) < 20 or len(x_valid) < 5 or len(np.unique(y_train)) < 2:
        raise ValueError("Insufficient directional diversity for quantum model training")
    rng = np.random.default_rng(seed)
    if len(x_train) > train_limit:
        chosen = np.sort(rng.choice(len(x_train), size=train_limit, replace=False))
        x_fit, y_fit = x_train[chosen], y_train[chosen]
    else:
        x_fit, y_fit = x_train, y_train

    def objective(theta):
        probs = np.array([quantum_up_probability(row, theta) for row in x_fit])
        probs = np.clip(probs, 1e-7, 1.0 - 1e-7)
        cross_entropy = -np.mean(y_fit * np.log(probs) + (1.0 - y_fit) * np.log(1.0 - probs))
        return float(cross_entropy + 0.002 * np.dot(theta, theta))

    initial = rng.uniform(-0.35, 0.35, size=N_PARAMS)
    result = minimize(objective, initial, method="COBYLA",
                      options={"maxiter": maxiter, "rhobeg": 0.35, "tol": 1e-4})
    theta = np.asarray(result.x, dtype=float)
    valid_probs = np.array([quantum_up_probability(row, theta) for row in x_valid])
    accuracy = float(np.mean((valid_probs >= 0.5) == (y_valid >= 0.5)))
    brier = float(np.mean((valid_probs - y_valid) ** 2))
    return QuantumM5Model(theta.tolist(), len(x_fit), accuracy, brier)

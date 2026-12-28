"""Classical probabilistic baselines for setup evaluation."""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class BetaPosterior:
    alpha: float
    beta: float
    observations: int

    @property
    def mean(self) -> float:
        return self.alpha / (self.alpha + self.beta)

    def interval(self, confidence: float = 0.95, draws: int = 100_000, seed: int = 7):
        if not 0 < confidence < 1:
            raise ValueError("confidence must be between 0 and 1")
        samples = np.random.default_rng(seed).beta(self.alpha, self.beta, draws)
        tail = (1.0 - confidence) / 2.0
        return tuple(np.quantile(samples, [tail, 1.0 - tail]).tolist())


def beta_binomial_posterior(wins: int, losses: int, prior_alpha: float = 1.0,
                            prior_beta: float = 1.0) -> BetaPosterior:
    """Conjugate posterior for win probability from completed, non-overlapping trades."""
    if min(wins, losses) < 0 or min(prior_alpha, prior_beta) <= 0:
        raise ValueError("Counts must be non-negative and prior parameters positive")
    return BetaPosterior(prior_alpha + wins, prior_beta + losses, wins + losses)


def markov_transition_matrix(states, n_states: int, smoothing: float = 1.0) -> np.ndarray:
    """Estimate row-stochastic transition probabilities with additive smoothing."""
    values = np.asarray(states, dtype=int)
    if n_states < 2 or smoothing <= 0:
        raise ValueError("n_states must be >=2 and smoothing positive")
    if values.ndim != 1 or len(values) < 2 or np.any((values < 0) | (values >= n_states)):
        raise ValueError("Invalid state sequence")
    counts = np.full((n_states, n_states), smoothing, dtype=float)
    np.add.at(counts, (values[:-1], values[1:]), 1.0)
    return counts / counts.sum(axis=1, keepdims=True)


def monte_carlo_r_multiples(outcomes, simulations: int = 50_000, seed: int = 7):
    """Bootstrap completed trade R-multiples; return expectancy and drawdown samples."""
    values = np.asarray(outcomes, dtype=float)
    if values.ndim != 1 or len(values) < 2 or not np.isfinite(values).all():
        raise ValueError("At least two finite historical R-multiples are required")
    if simulations < 1:
        raise ValueError("simulations must be positive")
    rng = np.random.default_rng(seed)
    samples = rng.choice(values, size=(simulations, len(values)), replace=True)
    equity = np.cumsum(samples, axis=1)
    peaks = np.maximum.accumulate(np.maximum(equity, 0.0), axis=1)
    drawdown = np.max(peaks - equity, axis=1)
    return {"expectancy_r": float(values.mean()),
            "probability_positive_total": float((equity[:, -1] > 0).mean()),
            "drawdown_r_p95": float(np.quantile(drawdown, 0.95)),
            "sample_count": int(len(values)), "simulation_count": int(simulations)}

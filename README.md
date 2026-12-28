# Quantum Trade — ICT / NQ M5

Research and backtesting engine for **ICT-informed NQ futures setups on M5**, combining causal market-structure features with probabilistic and stochastic models. Quantum-inspired components are experimental research modules, not claims of quantum advantage.

## Design principles

- M5 is the execution timeframe. Higher-timeframe data may be added later only as explicitly timestamped context.
- Closed candles only for confirmed signals. No future bars in feature construction.
- ICT concepts are deterministic features; probabilistic models estimate conditional outcomes from historical, out-of-sample observations.
- Classical stochastic models are the production baseline. Quantum-inspired models are isolated, optional experiments and must beat the baseline in controlled tests before influencing decisions.
- No HFT, tick-level execution, or latency optimization.
- Every result must include transaction costs, slippage assumptions, sample size, and walk-forward evaluation.

## Initial research architecture

1. Data contract and candle validation.
2. Causal ICT features: swing points, liquidity sweeps, FVG, displacement and market-structure shift.
3. Stochastic estimation: Beta-Binomial setup posterior, Markov regime transitions and Monte Carlo trade-outcome simulation.
4. Quantum-inspired stochastic walk: density-matrix evolution mixing coherent transitions and classical stochastic jumps.
5. Decision layer: transparent confluence gates; no autonomous execution.
6. Tests and reproducible research.

## Scope and limitations

This repository starts as a research/backtesting codebase. It does not connect to a broker, submit orders, or claim predictive accuracy. A simulated quantum-inspired process is still a classical numerical simulation; actual quantum execution would require a quantum backend and separate resource/cost analysis.

## Install

Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
```

## Data format

CSV with lowercase columns: `timestamp,open,high,low,close,volume`. Timestamps must be parseable and unique. The engine validates OHLC consistency and sorts nothing silently.

## Status

REV 0.1 — repository foundation and first causal research modules.

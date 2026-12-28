# Technology assessment — quantum finance and ICT M5

## Decision
Build a project-owned ICT + classical stochastic engine, then evaluate quantum-inspired methods as isolated experimental modules. Reuse established quantum SDKs for circuit construction and benchmarking only when a concrete algorithm needs them. Do not make a generic quantum-finance package the trading strategy.

## Existing projects reviewed

### NEASQC QQuantLib
- Repository: https://github.com/NEASQC/FinancialApplications
- Python library built on Eviden myQLM.
- Includes data loading into quantum circuits, amplitude amplification, phase estimation, amplitude estimation, financial applications, and quantum machine learning workflows for Value-at-Risk.
- Its documented benchmark examples include probability estimation and derivative/futures price estimation.
- Relevance here: useful reference for amplitude-estimation experiments and probabilistic risk calculations. It does not provide an ICT M5 market-structure strategy or validated NQ entry signals.
- License shown by repository: EUPL-1.2. Review obligations before copying or redistributing any code.

### IBM tutorial: Connecting Quantum Computing with Classical Stochastic Simulation
- Publication: WSC 2025, 7 December 2025.
- Demonstrates Monte Carlo integration and amplitude-estimation concepts with Python/Qiskit for finance.
- Relevance: a reproducible reference for future quantum amplitude-estimation experiments, not a drop-in trading system.

### Qiskit Finance
- The upstream repository is archived (read-only) as of 29 October 2026 and its README says it is no longer officially supported by IBM.
- Decision: do not select it as a core dependency. Existing code may still be useful as historical reference under its Apache-2.0 license.

### ICT / SMC reference library
- smart-money-concepts: https://github.com/joshyattridge/smart-money-concepts
- Provides Python indicators inspired by ICT/SMC such as FVG, order blocks, liquidity, swing highs/lows, BOS and CHoCH.
- Decision: use as a reference implementation and comparison oracle. Our own feature timestamps and causal behavior remain authoritative after tests.

## Current project dependencies
- NumPy: numerical arrays and complex-valued linear algebra.
- pandas: timestamped OHLCV and feature tables.
- SciPy: matrix exponential for finite-dimensional density-matrix evolution.
- pytest: automated tests.
- Ruff: static linting.

## Quantum terminology policy
- The current quantum stochastic walk is a classical numerical simulation of a density-matrix master equation with coherent and dissipative terms.
- It is quantum-inspired research code, not execution on a quantum processor.
- Quantum advantage, faster trading, improved predictive accuracy, and profit improvements must not be claimed without controlled benchmarks against classical baselines.

## Source references
- QQuantLib: https://github.com/NEASQC/FinancialApplications
- IBM WSC 2025 tutorial: https://research.ibm.com/publications/connecting-quantum-computing-with-classical-stochastic-simulation
- Qiskit Finance archive notice: https://github.com/qiskit-community/qiskit-finance
- ICT SMC library: https://github.com/joshyattridge/smart-money-concepts

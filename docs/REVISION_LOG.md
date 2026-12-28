# Revision log

## REV 0.1 — repository foundation

### Preserved
- No prior source files existed in the repository; the initial empty state was preserved as the baseline.

### Added
- Python package metadata and development dependencies.
- Strict OHLCV ingestion with UTC timestamp, ordering, duplicate, null, volume and candle-integrity checks.
- Causal ICT-inspired feature extraction for confirmed swings, liquidity sweeps, FVG, displacement and MSS.
- Beta-Binomial setup posterior, smoothed Markov transition estimation and reproducible Monte Carlo bootstrap over R-multiples.
- Experimental density-matrix quantum stochastic walk with coherent and dissipative dynamics.
- Transparent M5 decision gate with sample-size and posterior thresholds; candidate labels only, no order execution.
- Pytest suite, GitHub Actions workflow, research plan and technology assessment.

### Altered
- No existing components were modified because the repository was empty. A causal MSS implementation was corrected during this revision to use the confirmed pivot's actual price level rather than the confirmation candle's high/low.

### Removed
- Nothing.

### Verification
- Local isolated verification of the core modules: 9 tests passed; Python compile check passed.
- GitHub Actions workflow was created and triggered, but its hosted job failed before any steps ran (runner ID 0 and no job steps/logs exposed). Therefore the remote CI result is an infrastructure failure, not a passing CI validation. Re-run CI when a hosted runner is allocated.
- No NQ historical data has been backtested yet. No profitability or predictive-performance claim is made.

### Checkpoint
- Branch: main
- Initial repository bootstrap commit: 21bd5f0ac4d85a06c934fa96aadb031be32176d8
- Latest code/documentation changes are recorded in the main branch history.


## REV 0.2 — Qiskit quantum classifier and MT5 trade connector

### Preserved
- All REV 0.1 research modules and their interfaces remain in place.
- Existing ICT feature extraction, stochastic baselines and density-matrix quantum-inspired walk were not removed or replaced.

### Added
- Qiskit dependency and a three-qubit variational quantum classifier (VQC).
- Angle encoding of short momentum, medium momentum and relative volatility.
- Entangling circuit, trainable rotation gates and statevector probability readout.
- COBYLA parameter training using next-closed-candle direction labels and chronological holdout metrics.
- MetaTrader 5 Python connector for closed M5 candle ingestion, model training/loading, signal generation, risk-based volume calculation, stop/target construction, order pre-check and optional order submission.
- Signal-only mode is the default; live order submission requires the explicit `--live` flag.
- Tests for circuit construction, probability bounds and causal training labels.

### Altered
- Project dependencies now include Qiskit; MetaTrader5 is an optional Windows-only extra.
- README now documents the Qiskit VQC and MT5 runner.

### Removed
- Nothing.

### Verification status
- Source files and commit history were written to GitHub.
- GitHub Actions was triggered but the hosted job again failed without exposing any steps or logs. No remote CI pass is claimed.
- The current execution environment does not have Qiskit or a connected MetaTrader 5 terminal, so the quantum circuit has not yet been executed here and no broker order has been submitted.
- The model is a Qiskit circuit simulated with a classical statevector. It is not physical quantum hardware and no quantum advantage or trading profitability is claimed.

### Run command
```powershell
python -m pip install -e ".[mt5,dev]"
python -m quantum_trade.mt5_quantum --symbol "YOUR_NQ_SYMBOL"
```

Use `--live` only after confirming the broker symbol, contract specifications, account, and signal-only behavior.


## REV 0.3 — PowerShell quantum-circuit probe

### Preserved
- REV 0.1 and REV 0.2 modules and interfaces remain intact.
- The Qiskit VQC remains the calculation engine; no MT5 dependency is required for this probe.

### Added
- `scripts/Invoke-QuantumProbe.ps1`: PowerShell entry point that invokes the existing Qiskit VQC with deterministic input, prints the circuit, qubit/depth metadata, readout probabilities, probability normalization and threshold classification.
- README instructions for running the circuit probe without a broker or MT5 terminal.

### Altered
- README now separates the no-broker quantum calculation test from the optional MT5 connector workflow.

### Removed
- Nothing.

### Verification status
- The PowerShell entry point was committed to GitHub.
- A matching three-qubit statevector calculation was independently evaluated in this assistant's numerical environment for the default test vector: P(up)=0.12618638, P(down)=0.87381362, total probability=1.00000000. This validates the numerical example for the specified circuit operations, but it is not an execution of Qiskit or PowerShell.
- Qiskit and PowerShell are not installed in this execution environment; therefore the committed `.ps1` script itself has not been executed here. Run it locally to validate the installed Qiskit runtime.
- Synthetic inputs only: no NQ market data, backtest, predictive edge, or profitability result is claimed.

### Run
```powershell
.\\scripts\\Invoke-QuantumProbe.ps1
```

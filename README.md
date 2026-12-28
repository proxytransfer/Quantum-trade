# Quantum Trade — Qiskit VQC / MetaTrader 5 M5

A compact quantum-classifier trading prototype for **M5 candles**. The first executable model is a three-qubit variational quantum classifier (VQC) built with Qiskit and evaluated by an exact statevector simulator. The optional MetaTrader 5 connector reads closed M5 candles and can submit orders through the installed MT5 terminal.

## What is quantum here?

The decision model is a parameterized quantum circuit:
- 3 qubits with angle encoding of short momentum, medium momentum and volatility ratio.
- Entangling CNOT gates.
- Trainable rotation gates.
- Readout probability from the third qubit.
- Classical COBYLA optimization of the circuit parameters against next-candle direction labels.

The circuit is a real Qiskit quantum circuit, but in this setup it is simulated classically using a statevector. It is not a physical QPU and no quantum speedup or trading edge is claimed.

## Install

Python 3.11+ is recommended. On the Windows machine running the MetaTrader 5 terminal:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[mt5,dev]"
pytest
```

## PowerShell quantum-circuit probe (no broker required)

After installing the project dependencies, run from the repository root:

```powershell
python -m pip install -e ".[dev]"
.\\scripts\\Invoke-QuantumProbe.ps1
```

This executes the actual Qiskit circuit with a deterministic feature vector and prints the circuit, readout probabilities and threshold decision. The default vector is synthetic and is only a circuit smoke test; it is not evidence of market predictability or profitability. You can supply three feature angles and six variational parameters with `-Features` and `-Theta`.

## Run

Connect and log in to the MetaTrader 5 terminal first. Use the exact broker symbol, including any suffix.

Signal-only mode (default; does not submit orders):

```powershell
python -m quantum_trade.mt5_quantum --symbol "YOUR_NQ_SYMBOL"
```

Explicit live mode (submits orders after MT5 order_check):

```powershell
python -m quantum_trade.mt5_quantum --symbol "YOUR_NQ_SYMBOL" --live
```

Optional parameters:
- `--risk 0.0025`: risk fraction of account equity per trade (default 0.25%).
- `--threshold 0.60`: BUY when P(up) >= threshold; SELL when P(up) <= 1-threshold.
- `--bars 1200`: historical closed M5 candles requested for training.
- `--retrain`: retrain and overwrite the local model.
- `--model quantum_m5_model.json`: model parameter file.

The runner trains once, then evaluates only newly closed M5 bars. It skips entries when a position already exists on the symbol. Stops are based on 1.5 × mean 14-bar range and target is 2R. Volume is estimated from account equity, configured risk fraction and broker tick-value metadata. Broker symbol settings and contract specifications must be checked before live use.

## Current limits

- This is a minimal quantum-model-to-MT5 execution prototype, not a finished ICT strategy.
- It uses next-candle direction labels; no ICT filters, session logic, news filter or portfolio logic are included yet.
- The validation metrics are diagnostic only; a single chronological holdout is not proof of profitability.
- The runner defaults to signal-only mode. Real orders require the explicit `--live` flag.
- MT5 Python integration requires a Windows environment with a running, logged-in MetaTrader 5 terminal.
- A Qiskit statevector simulation is not equivalent to execution on quantum hardware.

## Existing research modules

The repository's ICT feature extraction, classical stochastic baselines and density-matrix quantum-inspired walk remain intact. The new VQC is the first quantum-circuit model connected to an order-execution interface.

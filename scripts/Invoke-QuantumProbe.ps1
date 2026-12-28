param(
    [double[]]$Features = @(0.72, -0.31, 0.48),
    [double[]]$Theta = @(0.21, -0.17, -0.34, 0.29, 0.42, -0.11),
    [double]$BuyThreshold = 0.60,
    [double]$SellThreshold = 0.40
)

$ErrorActionPreference = "Stop"

if ($Features.Count -ne 3) { throw "Features must contain exactly 3 values." }
if ($Theta.Count -ne 6) { throw "Theta must contain exactly 6 values." }
if ($SellThreshold -ge $BuyThreshold) { throw "SellThreshold must be lower than BuyThreshold." }

$python = Get-Command python -ErrorAction Stop
$featuresJson = ConvertTo-Json -InputObject @($Features) -Compress
$thetaJson = ConvertTo-Json -InputObject @($Theta) -Compress
$buy = $BuyThreshold.ToString([Globalization.CultureInfo]::InvariantCulture)
$sell = $SellThreshold.ToString([Globalization.CultureInfo]::InvariantCulture)

$code = @'
import json
import sys
import numpy as np
import qiskit
from quantum_trade.quantum_classifier import make_quantum_circuit, quantum_up_probability

features = np.asarray(json.loads(sys.argv[1]), dtype=float)
theta = np.asarray(json.loads(sys.argv[2]), dtype=float)
buy_threshold = float(sys.argv[3])
sell_threshold = float(sys.argv[4])

circuit = make_quantum_circuit(features, theta)
p_up = quantum_up_probability(features, theta)
p_down = 1.0 - p_up

if p_up >= buy_threshold:
    decision = "BUY candidate"
elif p_up <= sell_threshold:
    decision = "SELL candidate"
else:
    decision = "WAIT"

print("QUANTUM TRADE | STATEVECTOR PROBE")
print(f"Qiskit: {qiskit.__version__}")
print(f"Qubits: {circuit.num_qubits}")
print(f"Depth: {circuit.depth()}")
print(f"Feature angles: {features.tolist()}")
print(f"Variational parameters: {theta.tolist()}")
print()
print(circuit.draw(output="text"))
print(f"P(up / readout |1>):   {p_up:.8f}")
print(f"P(down / readout |0>): {p_down:.8f}")
print(f"Probability sum:       {p_up + p_down:.8f}")
print(f"Thresholds: SELL <= {sell_threshold:.3f}; BUY >= {buy_threshold:.3f}")
print(f"Output: {decision}")
print()
print("NOTE: deterministic synthetic input; this is a circuit smoke test, not a market backtest.")
'@

& $python.Source -c $code $featuresJson $thetaJson $buy $sell
if ($LASTEXITCODE -ne 0) { throw "Quantum probe failed with exit code $LASTEXITCODE." }

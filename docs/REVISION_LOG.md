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

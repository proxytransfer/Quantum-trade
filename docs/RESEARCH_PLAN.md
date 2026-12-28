# Research plan — ICT Quant M5

## Objective
Develop and test a causal research engine for NQ futures on M5. ICT is the setup language; statistical and stochastic methods estimate conditional outcomes. Quantum-inspired dynamics remain an experimental feature until ablation tests show incremental value.

## Model hierarchy

1. **ICT deterministic layer:** confirmed swing points, buy-side/sell-side liquidity sweeps, three-candle FVG, displacement and MSS. All features are timestamped when observable.
2. **Classical probability baseline:** Beta-Binomial posterior per setup family and market regime. Store only completed trades; prevent overlapping labels from contaminating the sample.
3. **Stochastic layer:** Markov regime transitions and bootstrap Monte Carlo over net R-multiples, including commissions and slippage.
4. **Quantum-inspired research:** continuous-time quantum stochastic walk on a finite market-state graph. This is a classical simulation of a density-matrix equation, not quantum hardware.
5. **Decision layer:** transparent confluence gates and minimum sample thresholds. Candidate signals only; no broker execution.

## Evaluation protocol

- Use chronological train/validation/test splits and walk-forward retraining.
- Keep all feature calculations causal; a swing is available only after its right-side confirmation bars close.
- Label outcomes using executable entry assumptions, stop/target rules and realistic fees/slippage.
- Compare ICT-only, ICT + classical stochastic, ICT + quantum-inspired, and full model by ablation.
- Report trade count, expectancy in R, profit factor, max drawdown, MAE/MFE, calibration/Brier score and confidence intervals.
- Include session and volatility-regime breakdowns. Do not optimize against the final holdout.
- Reject complexity that does not improve out-of-sample net expectancy or risk-adjusted performance.

## Next revisions

- REV 0.2: session windows, PDH/PDL, Asia/London/New York liquidity, killzones and setup labels.
- REV 0.3: event-based trade simulator with conservative same-bar stop/target handling and transaction costs.
- REV 0.4: walk-forward evaluation and probability calibration.
- REV 0.5: benchmark quantum-inspired walk against classical Markov/Monte Carlo baselines.
- REV 0.6: integrate a vetted ICT/SMC library as a reference implementation, not as an unquestioned source of signals.

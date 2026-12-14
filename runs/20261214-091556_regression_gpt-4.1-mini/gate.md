# CI gate: FAIL

- Run: `20261214-091556_regression_gpt-4.1-mini` · model `openai/gpt-4.1-mini`
- Baseline: `20261214-090845_regression_gpt-4.1-mini` (commit 195b407, 3 epochs)
- Cases compared: 19
- Pass rate: 0.74 now vs 0.96 baseline
- Mean per-case change: -0.23 [-0.42, -0.05] (95% bootstrap over cases)

## Why it failed
- pass rate significantly below baseline (95% interval of the per-case difference is entirely below 0)
- regression cases broken (passed every baseline epoch, fail every epoch now): mt12, mt20, mt29, mt30

## Cases that dropped

| Case | Baseline | Now |
| --- | --- | --- |
| mt12 | 1.00 | 0.00 |
| mt20 | 1.00 | 0.00 |
| mt29 | 1.00 | 0.00 |
| mt30 | 1.00 | 0.00 |
| mt33 | 1.00 | 0.67 |

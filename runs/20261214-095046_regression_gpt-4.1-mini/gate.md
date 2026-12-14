# CI gate: PASS

- Run: `20261214-095046_regression_gpt-4.1-mini` · model `openai/gpt-4.1-mini`
- Baseline: `20261214-090845_regression_gpt-4.1-mini` (commit 195b407, 3 epochs)
- Cases compared: 19
- Pass rate: 0.95 now vs 0.96 baseline
- Mean per-case change: -0.02 [-0.12, +0.09] (95% bootstrap over cases)

## Cases that dropped

| Case | Baseline | Now |
| --- | --- | --- |
| mt29 | 1.00 | 0.33 |
| mt30 | 1.00 | 0.67 |

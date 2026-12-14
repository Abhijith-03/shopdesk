# retrieval-hybrid · none/none

| Field | Value |
| --- | --- |
| Run id | `20261214-092755_retrieval-hybrid_none` |
| Suite | retrieval-hybrid |
| Agent model | `search:hybrid` |
| Prompt version | p1.9 |
| Policy version | 1.0 |
| Git commit | c4789f9-dirty |
| Dataset | `evals/datasets/retrieval.jsonl` (sha256 ffd69f576d15, version p4.1) |
| Samples × epochs | 60 × 1 (60 runs) |
| Task args | `{"mode": "hybrid", "distractors": false, "include_superseded": false, "ids": null, "tag": null}` |
| Date | 2026-12-14T09:27:55+05:30 |
| Status | success |
| Inspect log | [2026-12-14T03-57-55-00-00_retrieval_d745hh5DVUVymYE76ae9hC.eval](../../logs/2026-12-14T03-57-55-00-00_retrieval_d745hh5DVUVymYE76ae9hC.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| retrieval_scorer | 0.85 [0.74, 0.92] |
| pass_rate (all scorers) | 0.85 [0.74, 0.92] |
| distractor@3 (mean) | 0.00 [0.00, 0.00] |
| hit@3 (mean) | 0.85 [0.75, 0.93] |
| recall@3 (mean) | 0.82 [0.72, 0.92] |
| reciprocal_rank (mean) | 0.76 [0.67, 0.85] |
| superseded@3 (mean) | 0.00 [0.00, 0.00] |

## By tag

| Tag | n samples | retrieval_scorer | all |
| --- | --- | --- | --- |
| direct | 20 | 0.95 [0.76, 0.99] | 0.95 [0.76, 0.99] |
| hinglish | 5 | 0.80 [0.38, 0.96] | 0.80 [0.38, 0.96] |
| other | 5 | 0.80 [0.38, 0.96] | 0.80 [0.38, 0.96] |
| outdated-trap | 10 | 0.90 [0.60, 0.98] | 0.90 [0.60, 0.98] |
| paraphrase | 20 | 0.75 [0.53, 0.89] | 0.75 [0.53, 0.89] |

## Tokens, cost, duration

- Agent tokens: 0 in / 0 out, cost $0.0000
- Total cost: $0.0000
- Duration: 1 s

## Compared with the previous run

Compared with [20261214-092720_retrieval-hybrid_none](../20261214-092720_retrieval-hybrid_none/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| retrieval_scorer | 0.85 [0.74, 0.92] | 0.85 [0.74, 0.92] | unchanged (within noise, +0.00) |
| pass_rate (all scorers) | 0.85 [0.74, 0.92] | 0.85 [0.74, 0.92] | unchanged (within noise, +0.00) |
| distractor@3 (mean) | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | unchanged (within noise, +0.00) |
| hit@3 (mean) | 0.85 [0.75, 0.93] | 0.85 [0.75, 0.93] | unchanged (within noise, +0.00) |
| recall@3 (mean) | 0.81 [0.71, 0.89] | 0.82 [0.72, 0.92] | unchanged (within noise, +0.02) |
| reciprocal_rank (mean) | 0.75 [0.66, 0.84] | 0.76 [0.67, 0.85] | unchanged (within noise, +0.01) |
| superseded@3 (mean) | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | unchanged (within noise, +0.00) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)

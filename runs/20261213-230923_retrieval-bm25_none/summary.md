# retrieval-bm25 · none/none

| Field | Value |
| --- | --- |
| Run id | `20261213-230923_retrieval-bm25_none` |
| Suite | retrieval-bm25 |
| Agent model | `search:bm25` |
| Prompt version | p1.5 |
| Policy version | 1.0 |
| Git commit | 741e456-dirty |
| Dataset | `evals/datasets/retrieval.jsonl` (sha256 ffd69f576d15, version p4.1) |
| Samples × epochs | 60 × 1 (60 runs) |
| Task args | `{"mode": "bm25", "distractors": false, "include_superseded": false, "ids": null, "tag": null}` |
| Date | 2026-12-13T23:09:23+05:30 |
| Status | success |
| Inspect log | [2026-12-13T17-39-23-00-00_retrieval_XWmMMigbTtpEMrNuCGuafV.eval](../../logs/2026-12-13T17-39-23-00-00_retrieval_XWmMMigbTtpEMrNuCGuafV.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| retrieval_scorer | 0.80 [0.68, 0.88] |
| pass_rate (all scorers) | 0.80 [0.68, 0.88] |
| distractor@3 (mean) | 0.00 [0.00, 0.00] |
| hit@3 (mean) | 0.80 [0.70, 0.90] |
| recall@3 (mean) | 0.76 [0.66, 0.85] |
| reciprocal_rank (mean) | 0.68 [0.58, 0.77] |
| superseded@3 (mean) | 0.00 [0.00, 0.00] |

## By tag

| Tag | n samples | retrieval_scorer | all |
| --- | --- | --- | --- |
| direct | 20 | 0.95 [0.76, 0.99] | 0.95 [0.76, 0.99] |
| hinglish | 5 | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] |
| other | 5 | 0.60 [0.23, 0.88] | 0.60 [0.23, 0.88] |
| outdated-trap | 10 | 0.80 [0.49, 0.94] | 0.80 [0.49, 0.94] |
| paraphrase | 20 | 0.65 [0.43, 0.82] | 0.65 [0.43, 0.82] |

## Tokens, cost, duration

- Agent tokens: 0 in / 0 out, cost unknown
- Total cost: unknown
- Duration: 2 s

## Compared with the previous run

No previous run of this suite on this model.

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)

# rag_answers-rag · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261213-232916_rag_answers-rag_gpt-4.1-mini` |
| Suite | rag_answers-rag |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.6 |
| Policy version | 1.0 |
| Git commit | 928e851-dirty |
| Dataset | `evals/datasets/retrieval.jsonl` (sha256 ffd69f576d15, version p4.1) |
| Samples × epochs | 60 × 1 (60 runs) |
| Task args | `{"variant": "rag", "distractors": false, "grader_model": null, "ids": null, "tag": null}` |
| Date | 2026-12-13T23:29:16+05:30 |
| Status | success |
| Inspect log | [2026-12-13T17-59-16-00-00_rag-answers_iucWzBU3H23t5w5yL2hJfV.eval](../../logs/2026-12-13T17-59-16-00-00_rag-answers_iucWzBU3H23t5w5yL2hJfV.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| answer_correct | 0.77 [0.65, 0.86] |
| faithfulness | 1.00 [0.94, 1.00] |
| retrieval_hit | 0.62 [0.49, 0.73] |
| pass_rate (all scorers) | 0.62 [0.49, 0.73] |
| no_answer (mean) | 0.20 [0.10, 0.30] |
| searched (mean) | 0.80 [0.70, 0.90] |
| uses_outdated (mean) | 0.00 [0.00, 0.00] |

## By tag

| Tag | n samples | answer_correct | faithfulness | retrieval_hit | all |
| --- | --- | --- | --- | --- | --- |
| direct | 20 | 0.80 [0.58, 0.92] | 1.00 [0.84, 1.00] | 0.75 [0.53, 0.89] | 0.75 [0.53, 0.89] |
| hinglish | 5 | 0.80 [0.38, 0.96] | 1.00 [0.57, 1.00] | 0.60 [0.23, 0.88] | 0.60 [0.23, 0.88] |
| other | 5 | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] | 0.80 [0.38, 0.96] | 0.80 [0.38, 0.96] |
| outdated-trap | 10 | 0.90 [0.60, 0.98] | 1.00 [0.72, 1.00] | 0.70 [0.40, 0.89] | 0.70 [0.40, 0.89] |
| paraphrase | 20 | 0.60 [0.39, 0.78] | 1.00 [0.84, 1.00] | 0.40 [0.22, 0.61] | 0.40 [0.22, 0.61] |

## Tokens, cost, duration

- Agent tokens: 177,516 in / 4,411 out, cost $0.0781
- openai/gpt-4.1-mini (simulator/judge): 75,520 in / 8,187 out, cost $0.0433
- Total cost: $0.1214
- Duration: 17 s

## Compared with the previous run

Compared with [20261213-232518_rag_answers-rag_gpt-4.1-mini](../20261213-232518_rag_answers-rag_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| answer_correct | 0.62 [0.49, 0.73] | 0.77 [0.65, 0.86] | unchanged (within noise, +0.15) |
| faithfulness | 0.98 [0.91, 1.00] | 1.00 [0.94, 1.00] | unchanged (within noise, +0.02) |
| retrieval_hit | 0.38 [0.27, 0.51] | 0.62 [0.49, 0.73] | unchanged (within noise, +0.23) |
| pass_rate (all scorers) | 0.38 [0.27, 0.51] | 0.62 [0.49, 0.73] | unchanged (within noise, +0.23) |
| no_answer (mean) | 0.33 [0.22, 0.45] | 0.20 [0.10, 0.30] | unchanged (within noise, -0.13) |
| searched (mean) | 0.50 [0.38, 0.63] | 0.80 [0.70, 0.90] | better |
| uses_outdated (mean) | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | unchanged (within noise, +0.00) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)

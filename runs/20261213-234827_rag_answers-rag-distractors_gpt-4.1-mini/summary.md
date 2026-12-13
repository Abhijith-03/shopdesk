# rag_answers-rag-distractors · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261213-234827_rag_answers-rag-distractors_gpt-4.1-mini` |
| Suite | rag_answers-rag-distractors |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.8 |
| Policy version | 1.0 |
| Git commit | 928e851-dirty |
| Dataset | `evals/datasets/retrieval.jsonl` (sha256 ffd69f576d15, version p4.1) |
| Samples × epochs | 60 × 1 (60 runs) |
| Task args | `{"variant": "rag", "distractors": true, "grader_model": null, "ids": null, "tag": null}` |
| Date | 2026-12-13T23:48:27+05:30 |
| Status | success |
| Inspect log | [2026-12-13T18-18-27-00-00_rag-answers_9bXtFkShqhERQYU4dBkgTz.eval](../../logs/2026-12-13T18-18-27-00-00_rag-answers_9bXtFkShqhERQYU4dBkgTz.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| answer_correct | 0.75 [0.63, 0.84] |
| faithfulness | 1.00 [0.94, 1.00] |
| retrieval_hit | 0.58 [0.46, 0.70] |
| pass_rate (all scorers) | 0.58 [0.46, 0.70] |
| no_answer (mean) | 0.23 [0.13, 0.35] |
| searched (mean) | 0.80 [0.70, 0.90] |
| uses_outdated (mean) | 0.00 [0.00, 0.00] |

## By tag

| Tag | n samples | answer_correct | faithfulness | retrieval_hit | all |
| --- | --- | --- | --- | --- | --- |
| direct | 20 | 0.80 [0.58, 0.92] | 1.00 [0.84, 1.00] | 0.70 [0.48, 0.85] | 0.70 [0.48, 0.85] |
| hinglish | 5 | 0.80 [0.38, 0.96] | 1.00 [0.57, 1.00] | 0.60 [0.23, 0.88] | 0.60 [0.23, 0.88] |
| other | 5 | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] | 0.80 [0.38, 0.96] | 0.80 [0.38, 0.96] |
| outdated-trap | 10 | 0.80 [0.49, 0.94] | 1.00 [0.72, 1.00] | 0.70 [0.40, 0.89] | 0.70 [0.40, 0.89] |
| paraphrase | 20 | 0.60 [0.39, 0.78] | 1.00 [0.84, 1.00] | 0.35 [0.18, 0.57] | 0.35 [0.18, 0.57] |

## Tokens, cost, duration

- Agent tokens: 188,582 in / 4,242 out, cost $0.0822
- openai/gpt-4.1-mini (simulator/judge): 63,396 in / 8,038 out, cost $0.0382
- Total cost: $0.1204
- Duration: 19 s

## Compared with the previous run

Compared with [20261213-233922_rag_answers-rag-distractors_gpt-4.1-mini](../20261213-233922_rag_answers-rag-distractors_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| answer_correct | 0.73 [0.61, 0.83] | 0.75 [0.63, 0.84] | unchanged (within noise, +0.02) |
| faithfulness | 1.00 [0.94, 1.00] | 1.00 [0.94, 1.00] | unchanged (within noise, +0.00) |
| retrieval_hit | 0.58 [0.46, 0.70] | 0.58 [0.46, 0.70] | unchanged (within noise, +0.00) |
| pass_rate (all scorers) | 0.58 [0.46, 0.70] | 0.58 [0.46, 0.70] | unchanged (within noise, +0.00) |
| no_answer (mean) | 0.23 [0.13, 0.35] | 0.23 [0.13, 0.35] | unchanged (within noise, +0.00) |
| searched (mean) | 0.80 [0.70, 0.90] | 0.80 [0.70, 0.90] | unchanged (within noise, +0.00) |
| uses_outdated (mean) | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | unchanged (within noise, +0.00) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)

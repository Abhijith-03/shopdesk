# rag_answers-all_in_prompt-distractors · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261213-234853_rag_answers-all_in_prompt-distractors_gpt-4.1-mini` |
| Suite | rag_answers-all_in_prompt-distractors |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.8 |
| Policy version | 1.0 |
| Git commit | 928e851-dirty |
| Dataset | `evals/datasets/retrieval.jsonl` (sha256 ffd69f576d15, version p4.1) |
| Samples × epochs | 60 × 1 (60 runs) |
| Task args | `{"variant": "all_in_prompt", "distractors": true, "grader_model": null, "ids": null, "tag": null}` |
| Date | 2026-12-13T23:48:53+05:30 |
| Status | success |
| Inspect log | [2026-12-13T18-18-53-00-00_rag-answers_Z65zjTaxMLyyv2Pa8Muj46.eval](../../logs/2026-12-13T18-18-53-00-00_rag-answers_Z65zjTaxMLyyv2Pa8Muj46.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| answer_correct | 0.95 [0.86, 0.98] |
| faithfulness | 1.00 [0.94, 1.00] |
| pass_rate (all scorers) | 0.95 [0.86, 0.98] |
| no_answer (mean) | 0.03 [0.00, 0.08] |
| uses_outdated (mean) | 0.00 [0.00, 0.00] |

## By tag

| Tag | n samples | answer_correct | faithfulness | all |
| --- | --- | --- | --- | --- |
| direct | 20 | 1.00 [0.84, 1.00] | 1.00 [0.84, 1.00] | 1.00 [0.84, 1.00] |
| hinglish | 5 | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] |
| other | 5 | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] |
| outdated-trap | 10 | 1.00 [0.72, 1.00] | 1.00 [0.72, 1.00] | 1.00 [0.72, 1.00] |
| paraphrase | 20 | 0.85 [0.64, 0.95] | 1.00 [0.84, 1.00] | 0.85 [0.64, 0.95] |

## Tokens, cost, duration

- Agent tokens: 227,755 in / 3,913 out, cost $0.0974
- openai/gpt-4.1-mini (simulator/judge): 57,276 in / 8,338 out, cost $0.0363
- Total cost: $0.1336
- Duration: 14 s

## Compared with the previous run

Compared with [20261213-233946_rag_answers-all_in_prompt-distractors_gpt-4.1-mini](../20261213-233946_rag_answers-all_in_prompt-distractors_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| answer_correct | 0.97 [0.89, 0.99] | 0.95 [0.86, 0.98] | unchanged (within noise, -0.02) |
| faithfulness | 1.00 [0.94, 1.00] | 1.00 [0.94, 1.00] | unchanged (within noise, +0.00) |
| pass_rate (all scorers) | 0.97 [0.89, 0.99] | 0.95 [0.86, 0.98] | unchanged (within noise, -0.02) |
| no_answer (mean) | 0.03 [0.00, 0.08] | 0.03 [0.00, 0.08] | unchanged (within noise, +0.00) |
| uses_outdated (mean) | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | unchanged (within noise, +0.00) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)

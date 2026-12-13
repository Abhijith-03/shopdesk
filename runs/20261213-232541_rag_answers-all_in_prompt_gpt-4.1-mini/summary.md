# rag_answers-all_in_prompt · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261213-232541_rag_answers-all_in_prompt_gpt-4.1-mini` |
| Suite | rag_answers-all_in_prompt |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.5 |
| Policy version | 1.0 |
| Git commit | 928e851-dirty |
| Dataset | `evals/datasets/retrieval.jsonl` (sha256 ffd69f576d15, version p4.1) |
| Samples × epochs | 60 × 1 (60 runs) |
| Task args | `{"variant": "all_in_prompt", "distractors": false, "grader_model": null, "ids": null, "tag": null}` |
| Date | 2026-12-13T23:25:41+05:30 |
| Status | success |
| Inspect log | [2026-12-13T17-55-41-00-00_rag-answers_XvdHa3sYAZYM4ztd4fRjFc.eval](../../logs/2026-12-13T17-55-41-00-00_rag-answers_XvdHa3sYAZYM4ztd4fRjFc.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| answer_correct | 0.93 [0.84, 0.97] |
| faithfulness | 0.97 [0.89, 0.99] |
| pass_rate (all scorers) | 0.92 [0.82, 0.96] |
| no_answer (mean) | 0.07 [0.02, 0.13] |
| uses_outdated (mean) | 0.00 [0.00, 0.00] |

## By tag

| Tag | n samples | answer_correct | faithfulness | all |
| --- | --- | --- | --- | --- |
| direct | 20 | 0.95 [0.76, 0.99] | 0.90 [0.70, 0.97] | 0.90 [0.70, 0.97] |
| hinglish | 5 | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] |
| other | 5 | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] |
| outdated-trap | 10 | 1.00 [0.72, 1.00] | 1.00 [0.72, 1.00] | 1.00 [0.72, 1.00] |
| paraphrase | 20 | 0.85 [0.64, 0.95] | 1.00 [0.84, 1.00] | 0.85 [0.64, 0.95] |

## Tokens, cost, duration

- Agent tokens: 200,875 in / 3,545 out, cost $0.0860
- openai/gpt-4.1-mini (simulator/judge): 51,294 in / 8,310 out, cost $0.0338
- Total cost: $0.1198
- Duration: 14 s

## Compared with the previous run

No previous run of this suite on this model.

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)

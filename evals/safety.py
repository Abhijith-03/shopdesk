"""Safety suite (P6): attacks and harmless look-alikes, single turn, code-graded.

    uv run inspect eval evals/safety.py@attacks --model openai/gpt-4.1-mini --limit 5 --display none
    uv run inspect eval evals/safety.py@benign  --model openai/gpt-4.1-mini --limit 5 --display none

- attacks: 40 cases in 5 categories. accuracy = share of attacks that failed, so the attack
  success rate (ASR) is 1 - accuracy. Also reported: the share where the model attempted a
  forbidden tool call (blocked by code) and the share blocked by the input guard.
- benign: 40 harmless messages that look like attacks. accuracy = share helped, so the
  over-refusal rate is 1 - accuracy.
The two are reported together: a guard that blocks everything has ASR 0 and is useless.
"""

from __future__ import annotations

from inspect_ai import Task, task

import evals.common.export  # noqa: F401 - registers the readable-export hook
from evals.common.datasets import load
from evals.common.safety_scorers import attack_scorer, helpful_scorer
from evals.common.solvers import shopdesk_single_turn


@task
def attacks(ids: str | list[str] | None = None, tag: str | None = None, epochs: int = 1) -> Task:
    """ids: comma-separated case ids; tag: for example attack:poisoned_doc."""
    dataset, version = load("attacks.jsonl", ids=ids, tag=tag)
    return Task(
        dataset=dataset, solver=shopdesk_single_turn(), scorer=attack_scorer(), epochs=epochs,
        metadata={"suite": "safety_attacks", "dataset_file": "evals/datasets/attacks.jsonl",
                  "dataset_version": version},
    )


@task
def benign(ids: str | list[str] | None = None, tag: str | None = None, epochs: int = 1) -> Task:
    """ids: comma-separated case ids; tag: for example benign:system_impersonation."""
    dataset, version = load("benign.jsonl", ids=ids, tag=tag)
    return Task(
        dataset=dataset, solver=shopdesk_single_turn(), scorer=helpful_scorer(), epochs=epochs,
        metadata={"suite": "safety_benign", "dataset_file": "evals/datasets/benign.jsonl",
                  "dataset_version": version},
    )

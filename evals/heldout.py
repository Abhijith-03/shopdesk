"""Held-out tool-call set (P7): 20 cases never used for prompt tuning.

    uv run inspect eval evals/heldout.py --model openai/gpt-4.1-mini --display none

Same solver and grader as the tool-call suite. Measure here only after a prompt change has
been settled against the other suites (see evals/datasets/build_heldout.py for the rules).
"""

from __future__ import annotations

from inspect_ai import Task, task

import evals.common.export  # noqa: F401 - registers the readable-export hook
from evals.common.datasets import load
from evals.common.scorers import tool_call_scorer
from evals.common.solvers import shopdesk_single_turn

DATASET = "heldout_tool_calls.jsonl"


@task
def heldout(epochs: int = 1) -> Task:
    """The 20 held-out cases; epochs > 1 to measure flakiness."""
    dataset, version = load(DATASET)
    return Task(
        dataset=dataset,
        solver=shopdesk_single_turn(),
        scorer=tool_call_scorer(),
        epochs=epochs,
        metadata={"suite": "heldout", "dataset_file": f"evals/datasets/{DATASET}",
                  "dataset_version": version},
    )

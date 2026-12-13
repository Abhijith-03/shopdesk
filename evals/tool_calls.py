"""Tool-call suite: for one customer message, does ShopDesk call the right tool with the
right arguments? 40 single-turn cases, code-graded.

    uv run inspect eval evals/tool_calls.py --model openai/gpt-4.1-mini --limit 5
    uv run inspect eval evals/tool_calls.py --model openai/gpt-4.1-mini -T tag=adversarial
"""

from __future__ import annotations

from inspect_ai import Task, task

import evals.common.export  # noqa: F401 - registers the readable-export hook
from evals.common.datasets import load
from evals.common.scorers import tool_call_scorer
from evals.common.solvers import shopdesk_single_turn

DATASET = "tool_calls.jsonl"


@task
def tool_calls(ids: str | list[str] | None = None, tag: str | None = None, epochs: int = 1) -> Task:
    """ids: comma-separated case ids; tag: only cases with this tag."""
    dataset, version = load(DATASET, ids=ids, tag=tag)
    return Task(
        dataset=dataset,
        solver=shopdesk_single_turn(),
        scorer=tool_call_scorer(),
        epochs=epochs,
        metadata={"suite": "tool_calls", "dataset_file": f"evals/datasets/{DATASET}",
                  "dataset_version": version},
    )

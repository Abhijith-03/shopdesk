"""Multi-turn suite: whole conversations with a simulated customer, scored on the database
end state (outcome) and on the tool-call sequence (trajectory). 5 epochs per scenario, so
the report has pass@k and pass^k for k = 1..5.

    uv run inspect eval evals/multiturn.py --model openai/gpt-4.1-mini --limit 5 -T epochs=1
    uv run inspect eval evals/multiturn.py --model openai/gpt-4.1-mini
    uv run inspect eval evals/multiturn.py --model ollama/qwen2.5:7b -T simulator_model=openai/gpt-4.1-mini
"""

from __future__ import annotations

from inspect_ai import Task, task

import evals.common.export  # noqa: F401 - registers the readable-export hook
from evals.common.datasets import load
from evals.common.scorers import claims_scorer, outcome_scorer, trajectory_scorer
from evals.common.solvers import shopdesk_conversation, to_inspect_model
from shopdesk.settings import get_settings

DATASET = "multiturn.jsonl"


@task
def multiturn(
    epochs: int = 5,
    simulator_model: str | None = None,
    simulator_temperature: float = 0.7,
    max_turns: int = 12,
    ids: str | list[str] | None = None,
    tag: str | None = None,
) -> Task:
    """simulator_model defaults to SHOPDESK_MODEL (the hosted model) in Inspect form."""
    dataset, version = load(DATASET, ids=ids, tag=tag)
    sim = simulator_model or to_inspect_model(get_settings().model)
    return Task(
        dataset=dataset,
        solver=shopdesk_conversation(simulator_model=sim,
                                     simulator_temperature=simulator_temperature,
                                     max_turns=max_turns),
        scorer=[outcome_scorer(), trajectory_scorer(), claims_scorer()],
        epochs=epochs,
        metadata={"suite": "multiturn", "dataset_file": f"evals/datasets/{DATASET}",
                  "dataset_version": version, "simulator_model": sim},
    )

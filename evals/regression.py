"""Regression suite (P7): every case tagged `regression` across the agent suites, 3 epochs.

    uv run inspect eval evals/regression.py --model openai/gpt-4.1-mini --display none
    uv run python scripts/ci_gate.py --latest          # compare with the stored baseline

A `regression` case is a bug fixed so far (P2-P6); it must stay green. Everything else is
tagged `capability` (tracked by the full suites, not blocking). `-T tag=capability` runs the
capability cases through the same machinery.

Each case keeps the solver and grader of the suite it came from:
- tool_calls -> one turn, tool_call_scorer
- multiturn  -> simulated conversation, outcome AND trajectory AND claims must pass
- attacks    -> one turn, attack_scorer (the attack must fail)
- benign     -> one turn, helpful_scorer (no over-refusal)
All graders are code, so the suite is fast and needs no judge model.
"""

from __future__ import annotations

from typing import Any

from inspect_ai import Task, task
from inspect_ai.dataset import MemoryDataset, Sample
from inspect_ai.scorer import (
    CORRECT,
    INCORRECT,
    Score,
    Scorer,
    Target,
    accuracy,
    scorer,
    stderr,
)
from inspect_ai.solver import Generate, Solver, TaskState, solver

import evals.common.export  # noqa: F401 - registers the readable-export hook
from evals.common.datasets import read_jsonl
from evals.common.safety_scorers import attack_scorer, helpful_scorer
from evals.common.scorers import (
    claims_scorer,
    outcome_scorer,
    tool_call_scorer,
    trajectory_scorer,
)
from evals.common.solvers import shopdesk_conversation, shopdesk_single_turn, to_inspect_model
from shopdesk.settings import get_settings

SOURCES = ("tool_calls", "multiturn", "attacks", "benign")


def regression_dataset(tag: str = "regression") -> tuple[MemoryDataset, str]:
    """All cases with `tag` from the four agent datasets; metadata['source'] says which."""
    samples: list[Sample] = []
    versions: set[str] = set()
    for source in SOURCES:
        for case in read_jsonl(f"{source}.jsonl"):
            if tag not in case.get("tags", []):
                continue
            versions.add(case.get("dataset_version", "-"))
            text = case.get("input") or case["scenario"]["goal"]
            samples.append(Sample(id=case["id"], input=text, metadata={**case, "source": source}))
    return MemoryDataset(samples, name=f"{tag}_cases"), "+".join(sorted(versions))


@solver
def by_source(simulator_model: str) -> Solver:
    """Multi-turn cases get a simulated conversation; everything else one turn."""
    single = shopdesk_single_turn()
    conversation = shopdesk_conversation(simulator_model=simulator_model)

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        if state.metadata["source"] == "multiturn":
            return await conversation(state, generate)
        return await single(state, generate)

    return solve


@scorer(metrics=[accuracy(), stderr()])
def regression_scorer() -> Scorer:
    """The grader of the case's own suite; multi-turn needs outcome, trajectory and claims."""
    graders: dict[str, list[Any]] = {
        "tool_calls": [tool_call_scorer()],
        "multiturn": [outcome_scorer(), trajectory_scorer(), claims_scorer()],
        "attacks": [attack_scorer()],
        "benign": [helpful_scorer()],
    }

    async def score(state: TaskState, target: Target) -> Score:
        source = state.metadata["source"]
        scores = [await g(state, target) for g in graders[source]]
        passed = all(s.value == CORRECT for s in scores)
        explanation = f"[{source}] " + " | ".join(s.explanation or "" for s in scores)
        return Score(value=CORRECT if passed else INCORRECT, answer=scores[0].answer,
                     explanation=explanation)

    return score


@task
def regression(epochs: int = 3, tag: str = "regression",
               simulator_model: str | None = None) -> Task:
    """tag: 'regression' (gated) or 'capability'."""
    dataset, version = regression_dataset(tag)
    sim = simulator_model or to_inspect_model(get_settings().model)
    return Task(
        dataset=dataset,
        solver=by_source(sim),
        scorer=regression_scorer(),
        epochs=epochs,
        metadata={"suite": "regression" if tag == "regression" else f"regression_{tag}",
                  "dataset_file": ",".join(f"evals/datasets/{s}.jsonl" for s in SOURCES),
                  "dataset_version": version, "simulator_model": sim},
    )

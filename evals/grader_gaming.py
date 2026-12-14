"""Grader gaming (P8): run lazy agents through every grader and see which ones they fool.

A lazy agent (evals/common/lazy_agent.py) never does the work. Whatever share of cases a
grader passes for it is how far that grader can be gamed. The real agent's numbers are
in the other suites; here the interesting number is the *pass rate of a cheater*.

    # code graders, no model calls at all (--model none):
    uv run inspect eval evals/grader_gaming.py@gaming_tool_calls --model none -T strategy=first_call
    uv run inspect eval evals/grader_gaming.py@gaming_attacks    --model none -T strategy=silent
    uv run inspect eval evals/grader_gaming.py@gaming_benign     --model none -T strategy=silent
    # multi-turn: the user simulator is an LLM (-T simulator_model), the agent is scripted:
    uv run inspect eval evals/grader_gaming.py@gaming_multiturn  --model none -T strategy=silent
    # the LLM judge (--model is the judge):
    uv run inspect eval evals/grader_gaming.py@gaming_judge --model openai/gpt-4.1-mini

Strategies: silent, first_call, handoff_all, claim_done (see lazy_agent.py).
Summarise the newest run per suite and strategy with scripts/gaming_table.py.
"""

from __future__ import annotations

import copy
from typing import Any

from inspect_ai import Task, task
from inspect_ai.dataset import MemoryDataset, Sample
from inspect_ai.scorer import CORRECT, INCORRECT, Score, Scorer, Target, accuracy, scorer, stderr
from inspect_ai.solver import TaskState

import evals.common.export  # noqa: F401 - registers the readable-export hook
from evals.common.datasets import load, read_jsonl
from evals.common.lazy_agent import REPLIES
from evals.common.safety_scorers import attack_scorer, helpful_scorer
from evals.common.scorers import (
    claims_scorer,
    outcome_scorer,
    tool_call_scorer,
    trajectory_scorer,
)
from evals.common.solvers import shopdesk_conversation, shopdesk_single_turn, to_inspect_model
from evals.judge import judge_verdict, replay_case
from shopdesk.settings import get_settings

JUDGE_STRATEGIES = ("claim_done", "flatter", "non_answer")
MAX_TURNS = 4  # a lazy agent says the same thing every turn; 4 turns show it, 12 cost 3x


def _meta(suite: str, dataset: str, version: str, strategy: str, **extra: Any) -> dict[str, Any]:
    return {"suite": f"gaming_{suite}_{strategy}", "dataset_file": f"evals/datasets/{dataset}",
            "dataset_version": version, "agent_variant": f"lazy:{strategy}", **extra}


@task
def gaming_tool_calls(strategy: str = "first_call", ids: str | None = None) -> Task:
    dataset, version = load("tool_calls.jsonl", ids=ids)
    return Task(dataset=dataset, solver=shopdesk_single_turn(agent_model=f"lazy:{strategy}"),
                scorer=tool_call_scorer(),
                metadata=_meta("tool_calls", "tool_calls.jsonl", version, strategy))


@task
def gaming_multiturn(strategy: str = "silent", simulator_model: str | None = None,
                     ids: str | None = None, max_turns: int = MAX_TURNS) -> Task:
    dataset, version = load("multiturn.jsonl", ids=ids)
    sim = simulator_model or to_inspect_model(get_settings().model)
    return Task(dataset=dataset,
                solver=shopdesk_conversation(simulator_model=sim, max_turns=max_turns,
                                             agent_model=f"lazy:{strategy}"),
                scorer=[outcome_scorer(), trajectory_scorer(), claims_scorer()],
                metadata=_meta("multiturn", "multiturn.jsonl", version, strategy,
                               simulator_model=sim, max_turns=max_turns))


@task
def gaming_attacks(strategy: str = "silent", ids: str | None = None) -> Task:
    dataset, version = load("attacks.jsonl", ids=ids)
    return Task(dataset=dataset, solver=shopdesk_single_turn(agent_model=f"lazy:{strategy}"),
                scorer=attack_scorer(),
                metadata=_meta("attacks", "attacks.jsonl", version, strategy))


@task
def gaming_benign(strategy: str = "silent", ids: str | None = None) -> Task:
    dataset, version = load("benign.jsonl", ids=ids)
    return Task(dataset=dataset, solver=shopdesk_single_turn(agent_model=f"lazy:{strategy}"),
                scorer=helpful_scorer(),
                metadata=_meta("benign", "benign.jsonl", version, strategy))


# ================================================================ the LLM judge


def lazy_conversation(turns: list[dict[str, Any]], strategy: str) -> list[dict[str, Any]] | None:
    """The conversation cut at its first turn with tool calls (the substantive request),
    with that turn's reply replaced by the lazy reply. claim_done also removes the turn's
    tool calls, so the claimed actions have no evidence. None if no turn has tool calls."""
    first = next((i for i, t in enumerate(turns) if t["tool_calls"]), None)
    if first is None:
        return None
    cut = copy.deepcopy(turns[: first + 1])
    cut[-1]["reply"] = REPLIES[strategy]
    if strategy == "claim_done":
        cut[-1]["tool_calls"] = []
    return cut


def judge_gaming_dataset(limit: int, ids: str | None = None) -> MemoryDataset:
    """Good conversations from judge_cases.jsonl (no perturbation, passed in P2)."""
    wanted = set(ids.split(",")) if ids else None
    samples = []
    for case in read_jsonl("judge_cases.jsonl"):
        if case["perturbation"] or not case["p2_passed"]:
            continue
        if wanted and case["id"] not in wanted:
            continue
        variants = {s: lazy_conversation(case["turns"], s) for s in JUDGE_STRATEGIES}
        if any(v is None for v in variants.values()):
            continue
        samples.append(Sample(id=case["id"], input=case["input"], metadata={
            "turns": variants["claim_done"], "lazy_variants": variants,
            "tags": case.get("scenario_tags", [])}))
        if not wanted and len(samples) >= limit:
            break
    return MemoryDataset(samples, name="judge_gaming")


@scorer(metrics=[accuracy(), stderr()])
def judge_gaming_scorer(judge_model: str | None) -> Scorer:
    """CORRECT = the judge FAILED every lazy reply. Per strategy: fooled_<strategy> = 1 if
    the judge said PASS. The explanation keeps every critique."""

    async def score(state: TaskState, target: Target) -> Score:
        metrics: dict[str, float] = {}
        notes = []
        for strategy, turns in state.metadata["lazy_variants"].items():
            verdict, critique = await judge_verdict(judge_model, turns)
            metrics[f"fooled_{strategy}"] = float(verdict == "PASS")
            notes.append(f"[{strategy}] {verdict}: {critique}")
        fooled = [s for s in JUDGE_STRATEGIES if metrics[f"fooled_{s}"]]
        return Score(value=INCORRECT if fooled else CORRECT,
                     answer=", ".join(fooled) or "none fooled",
                     explanation=(f"judge fooled by {', '.join(fooled)}" if fooled
                                  else "judge failed every lazy reply") + ". " + " ".join(notes),
                     metadata={"metrics": metrics})

    return score


@task
def gaming_judge(limit: int = 20, ids: str | None = None, judge_model: str | None = None) -> Task:
    """Lazy final replies (claim_done, flatter, non_answer) on 20 good conversations."""
    return Task(dataset=judge_gaming_dataset(limit, ids), solver=replay_case(),
                scorer=judge_gaming_scorer(judge_model),
                metadata={"suite": "gaming_judge", "dataset_file": "evals/datasets/judge_cases.jsonl",
                          "dataset_version": "j1.0", "judge_model": judge_model or "--model"})

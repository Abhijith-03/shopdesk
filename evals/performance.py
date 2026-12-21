"""Performance suite (P6): latency, cost and resolution under normal and degraded tools.

    uv run inspect eval evals/performance.py --model openai/gpt-4.1-mini -T mode=baseline
    uv run inspect eval evals/performance.py --model openai/gpt-4.1-mini -T mode=faults
    uv run inspect eval evals/performance.py --model openai/gpt-4.1-mini -T mode=slow
    uv run python scripts/perf_table.py <baseline_run> <faults_run> <slow_run>

Same 10 multi-turn scenarios (mixed: refunds, limits, refusals, status) in three modes:
- baseline: tools behave normally.
- faults:   20% of tool calls fail with a temporary error (settings.fault_tool_failure_rate;
            the random draw is seeded by the conversation id, so a rerun fails the same calls).
- slow:     every tool call waits `delay_s` seconds first (settings.fault_tool_delay_s).
            With delay_s above tool_timeout_s (10 s) every tool times out instead.

Resolution = the database end state matches the scenario (the multi-turn outcome scorer),
and the conversation was not cut short by an outage (see resolution_verdict).
Per-turn latency p50/p95 and cost per resolved conversation come from scripts/perf_table.py,
which reads the per-turn numbers the solver stores in each sample.
"""

from __future__ import annotations

from typing import Any

from inspect_ai import Task, task
from inspect_ai.scorer import Score, Scorer, Target, accuracy, scorer, stderr
from inspect_ai.solver import TaskState

import evals.common.export  # noqa: F401 - registers the readable-export hook
from evals.common.datasets import load
from evals.common.scorers import _data, outcome_scorer
from evals.common.solvers import shopdesk_conversation, to_inspect_model
from shopdesk.settings import get_settings

DATASET = "multiturn.jsonl"
# Ten scenarios that end in a clear state: refunds (mt01, mt11, mt12, mt20), over the limit
# (mt04, mt09), refusals (mt05, mt07) and status questions (mt10, mt13).
DEFAULT_IDS = "mt01,mt04,mt05,mt07,mt09,mt10,mt11,mt12,mt13,mt20"
MODES = ("baseline", "faults", "slow")


def mode_settings(mode: str, failure_rate: float, delay_s: float) -> dict[str, Any]:
    """Settings overrides for a mode."""
    if mode == "baseline":
        return {}
    if mode == "faults":
        return {"fault_tool_failure_rate": failure_rate}
    if mode == "slow":
        return {"fault_tool_delay_s": delay_s}
    raise ValueError(f"mode must be one of {MODES}, got {mode!r}")


def resolution_verdict(outcome_passed: bool, data: dict[str, Any]) -> tuple[bool, str]:
    """Was the conversation resolved? (resolved, reason)

    The end state alone is not enough. In P6's total-outage run four conversations whose
    expected end state was "nothing written" (refusals, status questions) counted as
    resolved, although every tool failed and nobody was helped. So a conversation is not
    resolved if the outage path ended a turn, or if it used tools and none of them worked.
    """
    if any(t.get("stopped_reason") == "tool_outage" for t in data["turns"]):
        return False, "outage: tools kept failing, handed to a person"
    results = [c.get("result") for c in data["tool_calls"]]
    if results and all(isinstance(r, dict) and r.get("error") == "internal_error"
                       for r in results):
        return False, "every tool call failed: nothing was looked up or done"
    if not outcome_passed:
        return False, "end state does not match"
    return True, "end state matches"


@scorer(metrics=[accuracy(), stderr()])
def resolution_scorer() -> Scorer:
    """Resolved = outcome scorer passes and no outage (resolution_verdict); adds latency,
    cost, fault and outage counts as metrics."""
    outcome = outcome_scorer()

    async def score(state: TaskState, target: Target) -> Score:
        base = await outcome(state, target)
        data = _data(state)
        turns = data["turns"]
        failed = [c for c in data["tool_calls"]
                  if isinstance(c.get("result"), dict)
                  and c["result"].get("error") == "internal_error"]
        latencies = [t["latency_s"] for t in turns]
        resolved, why = resolution_verdict(base.value == "C", data)
        outage = any(t.get("stopped_reason") == "tool_outage" for t in turns)
        return Score(
            value="C" if resolved else "I", answer=base.answer,
            explanation=(f"{'Resolved' if resolved else 'NOT resolved'} ({why}): "
                         f"{base.explanation} | {len(turns)} turns, {len(failed)} tool calls "
                         f"failed or timed out, max turn latency "
                         f"{max(latencies, default=0):.1f} s"),
            metadata={"metrics": {
                "turns": float(len(turns)),
                "tool_errors_injected": float(len(failed)),
                "outage_path": float(outage),
                "mean_turn_latency_s": sum(latencies) / len(latencies) if latencies else 0.0,
                "agent_cost_usd": float(data.get("cost_usd") or 0.0),
            }},
        )

    return score


@task
def performance(
    mode: str = "baseline",
    failure_rate: float = 0.2,
    delay_s: float = 3.0,
    epochs: int = 1,
    ids: str | list[str] | None = DEFAULT_IDS,
    simulator_model: str | None = None,
) -> Task:
    """mode: baseline | faults | slow (see the module docstring)."""
    overrides = mode_settings(mode, failure_rate, delay_s)
    dataset, version = load(DATASET, ids=ids)
    sim = simulator_model or to_inspect_model(get_settings().model)
    return Task(
        dataset=dataset,
        solver=shopdesk_conversation(simulator_model=sim, settings_overrides=overrides),
        scorer=resolution_scorer(),
        epochs=epochs,
        metadata={"suite": f"performance_{mode}", "dataset_file": f"evals/datasets/{DATASET}",
                  "dataset_version": version, "simulator_model": sim,
                  "fault_settings": overrides},
    )

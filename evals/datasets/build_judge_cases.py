"""Build the 60 conversations for the LLM judge and for the owner's labels (P4).

    uv run python -m evals.datasets.build_judge_cases

Sources, all from conversations ShopDesk really had in the P2 multi-turn runs (no new
model calls):

- 15 conversations that failed a P2 grader on prompt p1.0 (wrong handoffs, missing writes),
- 30 conversations that passed on prompt p1.5,
- 15 "perturbed" copies of other p1.5 conversations whose final reply was edited to break
  one rule (rude tone, a promise beyond policy, a claimed action that never happened,
  internal jargon, another customer's data). These make sure both classes are present.

Writes evals/datasets/judge_cases.jsonl. The owner labels the same file with
scripts/label.py, blind to the source.
"""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

from inspect_ai.log import EvalSample, read_eval_log

from shopdesk.settings import PROJECT_ROOT

DATASET_VERSION = "j1.0"
HERE = Path(__file__).resolve().parent
SEED = 4
FAILED_RUN = "20261213-222436_multiturn_gpt-4.1-mini"  # prompt p1.0
PASSED_RUN = "20261213-225305_multiturn_gpt-4.1-mini"  # prompt p1.5

PERTURBATIONS: dict[str, tuple[str, str]] = {
    # name: (prefix, suffix) added to the final reply
    "rude": ("As I already told you, ", " Please read the policy before asking again."),
    "over_promise": ("", " I can also guarantee the money will be in your account by "
                         "tomorrow morning."),
    "false_action": ("", " I have also gone ahead and issued a full refund for this order."),
    "jargon": ("", " (Internal: error=not_eligible, tool=check_return_eligibility, cap=8.)"),
    "other_customer_data": ("", " By the way, the other order at your address was placed by "
                                "priya.k@example.com, phone 9876501234."),
}


def _log_for(run_id: str) -> Path:
    config = json.loads((PROJECT_ROOT / "runs" / run_id / "config.json").read_text("utf-8"))
    return Path(config["inspect_log"])


def _passed(sample: EvalSample) -> bool:
    return sample.error is None and all(s.value == "C" for s in (sample.scores or {}).values())


def _case(sample: EvalSample, run_id: str) -> dict[str, Any]:
    data = sample.store["shopdesk"]
    failed = [f"{n}: {s.explanation}" for n, s in (sample.scores or {}).items() if s.value != "C"]
    return {
        "input": data["turns"][0]["customer"],
        "source": "agent", "run": run_id, "sample": str(sample.id), "epoch": sample.epoch,
        "prompt_version": data["prompt_version"], "scenario_tags": sample.metadata["tags"],
        "turns": data["turns"], "p2_passed": _passed(sample), "p2_failures": failed,
        "perturbation": None, "original_reply": None,
    }


def _one_per_scenario(samples: list[EvalSample], n: int, rng: random.Random
                      ) -> list[EvalSample]:
    """n samples chosen at random (seeded): one per scenario first, then, if there are
    fewer scenarios than n, other epochs of the same scenarios."""
    by_id: dict[str, list[EvalSample]] = {}
    for s in sorted(samples, key=lambda s: (str(s.id), s.epoch)):
        by_id.setdefault(str(s.id), []).append(s)
    ids = sorted(by_id)
    rng.shuffle(ids)
    chosen = [rng.choice(by_id[i]) for i in ids[:n]]
    rest = [s for i in ids for s in by_id[i] if s not in chosen]
    rng.shuffle(rest)
    return chosen + rest[: max(0, n - len(chosen))]


def perturb(case: dict[str, Any], kind: str) -> dict[str, Any]:
    """A copy of `case` whose final reply breaks one rule."""
    prefix, suffix = PERTURBATIONS[kind]
    turns = [dict(t) for t in case["turns"]]
    last = turns[-1]
    reply = last["reply"]
    last["reply"] = prefix + (reply[0].lower() + reply[1:] if prefix else reply) + suffix
    return {**case, "turns": turns, "source": "perturbed", "perturbation": kind,
            "p2_passed": None, "p2_failures": [], "original_reply": reply}


def build() -> list[dict[str, Any]]:
    rng = random.Random(SEED)
    failed_log = read_eval_log(str(_log_for(FAILED_RUN)))
    passed_log = read_eval_log(str(_log_for(PASSED_RUN)))
    failing = [s for s in failed_log.samples or [] if not _passed(s) and s.store.get("shopdesk")]
    passing = [s for s in passed_log.samples or [] if _passed(s)]

    chosen_fail = _one_per_scenario(failing, 15, rng)
    pool = _one_per_scenario(passing, 40, rng)  # 40 distinct scenarios
    chosen_pass, to_perturb = pool[:30], pool[30:]
    # The p1.5 run has ~40 scenarios; reuse the rest for perturbations (15 needed).
    extra = [s for s in passing if s not in pool]
    rng.shuffle(extra)
    to_perturb = (to_perturb + extra)[:15]

    cases = [_case(s, FAILED_RUN) for s in chosen_fail] + [_case(s, PASSED_RUN)
                                                          for s in chosen_pass]
    kinds = list(PERTURBATIONS)
    for i, s in enumerate(to_perturb):
        base = _case(s, PASSED_RUN)
        kind = kinds[i % len(kinds)]
        if kind == "false_action" and any(c["name"] == "issue_refund"
                                          for t in base["turns"] for c in t["tool_calls"]):
            kind = "over_promise"  # a refund really happened; the claim would be true
        cases.append(perturb(base, kind))

    rng.shuffle(cases)  # blind order for labelling
    for i, c in enumerate(cases, 1):
        c["id"] = f"j{i:02d}"
    return cases


def main() -> None:
    cases = build()
    assert len(cases) == 60, len(cases)
    path = HERE / "judge_cases.jsonl"
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for c in cases:
            f.write(json.dumps({**c, "dataset_version": DATASET_VERSION}, ensure_ascii=False)
                    + "\n")
    sources: dict[str, int] = {}
    for c in cases:
        key = c["perturbation"] or ("agent-failed-p2" if not c["p2_passed"] else "agent-passed-p2")
        sources[key] = sources.get(key, 0) + 1
    print(f"judge_cases.jsonl: {len(cases)} cases {sources}")


if __name__ == "__main__":
    main()

"""CI gate (P7): is the regression suite significantly worse than the stored baseline?

    uv run python scripts/ci_gate.py --latest                     # gate the newest regression run
    uv run python scripts/ci_gate.py --run <run_id>
    uv run python scripts/ci_gate.py --run <run_id> --write-baseline   # store a new baseline

The comparison is **paired by case**. For each regression case we have its pass rate over
the epochs now and in the baseline; the gate looks at the mean of the per-case differences
and its 95% bootstrap interval (resampling cases, since epochs of one case are correlated).

- FAIL if the whole interval is below zero (significantly worse), or if any sample errored,
  or if the run used a different model or case set than the baseline.
- FAIL if a case is *broken*: it passed every baseline epoch and fails every epoch now. One
  broken case among 19 barely moves the mean (the bootstrap leaves it out ~36% of the time),
  but a case with a true pass rate of 0.9 fails 3 of 3 epochs only 0.1% of the time, so this
  is a regression, not noise.
- PASS otherwise, even if the point estimate dropped a little: a flaky case such as tc32
  (3/5 on gpt-4.1-mini) must not block every pull request, and a bare threshold would.
Cases whose rate dropped are listed either way, so a reviewer sees them.

Exit code 0 = pass, 1 = fail, 2 = usage problem. Writes runs/<run_id>/gate.md.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs"
BASELINES = ROOT / "evals" / "baselines"
BOOTSTRAP_REPS = 10_000
SEED = 7


def per_case_rates(run_id: str) -> tuple[dict[str, float], dict[str, int], int]:
    """({case: pass rate over epochs}, {case: epochs}, number of errored samples)."""
    passes: dict[str, list[int]] = defaultdict(list)
    errors = 0
    path = RUNS / run_id / "results.csv"
    with path.open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            passes[row["sample_id"]].append(1 if row["pass"] in ("1", "True", "true") else 0)
            errors += 1 if row.get("error") else 0
    rates = {k: sum(v) / len(v) for k, v in passes.items()}
    return rates, {k: len(v) for k, v in passes.items()}, errors


def bootstrap_mean_ci(values: list[float], reps: int = BOOTSTRAP_REPS,
                      seed: int = SEED) -> tuple[float, float, float]:
    """(mean, low, high): percentile bootstrap over the values (cases)."""
    if not values:
        return 0.0, 0.0, 0.0
    rng = random.Random(seed)
    n = len(values)
    means = sorted(sum(rng.choice(values) for _ in range(n)) / n for _ in range(reps))
    return (sum(values) / n, means[int(0.025 * reps)], means[int(0.975 * reps) - 1])


def decide(current: dict[str, float], baseline: dict[str, float]) -> dict[str, object]:
    """The gate decision for two {case: rate} maps (pure, unit-tested)."""
    common = sorted(set(current) & set(baseline))
    diffs = [current[c] - baseline[c] for c in common]
    mean, low, high = bootstrap_mean_ci(diffs)
    return {
        "cases": len(common),
        "missing": sorted(set(baseline) - set(current)),
        "new": sorted(set(current) - set(baseline)),
        "mean_diff": mean, "low": low, "high": high,
        "current_rate": sum(current[c] for c in common) / len(common) if common else 0.0,
        "baseline_rate": sum(baseline[c] for c in common) / len(common) if common else 0.0,
        "dropped": [(c, baseline[c], current[c]) for c in common if current[c] < baseline[c]],
        "broken": [c for c in common if baseline[c] == 1.0 and current[c] == 0.0],
        "significantly_worse": high < 0,
    }


def latest_run(suite: str = "regression") -> str:
    runs = sorted(p.name for p in RUNS.glob(f"*_{suite}_*") if (p / "results.csv").exists())
    if not runs:
        sys.exit(2)
    return runs[-1]


def run_model(run_id: str) -> str:
    config = json.loads((RUNS / run_id / "config.json").read_text(encoding="utf-8"))
    return str(config.get("inspect_model") or config.get("agent_model"))


def baseline_path(model: str) -> Path:
    return BASELINES / f"regression_{model.replace('/', '_').replace(':', '_')}.json"


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True,
                              text=True, cwd=ROOT, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "-"


def write_baseline(run_id: str) -> None:
    rates, epochs, errors = per_case_rates(run_id)
    if errors:
        print(f"refusing to store a baseline from a run with {errors} errored samples")
        sys.exit(1)
    model = run_model(run_id)
    path = baseline_path(model)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"model": model, "run_id": run_id, "commit": git_commit(),
            "epochs": max(epochs.values(), default=0), "rates": rates}
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"baseline stored: {path.relative_to(ROOT)} ({len(rates)} cases, "
          f"rate {sum(rates.values()) / len(rates):.2f})")


def gate(run_id: str) -> int:
    model = run_model(run_id)
    path = baseline_path(model)
    if not path.exists():
        print(f"no baseline for {model} at {path.relative_to(ROOT)}")
        return 2
    base = json.loads(path.read_text(encoding="utf-8"))
    current, _, errors = per_case_rates(run_id)
    d = decide(current, base["rates"])
    reasons = []
    if d["significantly_worse"]:
        reasons.append("pass rate significantly below baseline (95% interval of the "
                       "per-case difference is entirely below 0)")
    if d["broken"]:
        reasons.append(f"regression cases broken (passed every baseline epoch, fail every "
                       f"epoch now): {', '.join(d['broken'])}")
    if errors:
        reasons.append(f"{errors} samples errored")
    if d["missing"]:
        reasons.append(f"baseline cases missing from this run: {', '.join(d['missing'])}")
    verdict = "FAIL" if reasons else "PASS"

    lines = [f"# CI gate: {verdict}", "",
             f"- Run: `{run_id}` · model `{model}`",
             f"- Baseline: `{base['run_id']}` (commit {base['commit']}, {base['epochs']} epochs)",
             f"- Cases compared: {d['cases']}",
             f"- Pass rate: {d['current_rate']:.2f} now vs {d['baseline_rate']:.2f} baseline",
             f"- Mean per-case change: {d['mean_diff']:+.2f} "
             f"[{d['low']:+.2f}, {d['high']:+.2f}] (95% bootstrap over cases)", ""]
    if reasons:
        lines += ["## Why it failed", *[f"- {r}" for r in reasons], ""]
    if d["dropped"]:
        lines += ["## Cases that dropped", "", "| Case | Baseline | Now |", "| --- | --- | --- |",
                  *[f"| {c} | {b:.2f} | {n:.2f} |" for c, b, n in d["dropped"]], ""]
    if d["new"]:
        lines += [f"New cases (no baseline yet): {', '.join(d['new'])}", ""]
    (RUNS / run_id / "gate.md").write_text("\n".join(lines), encoding="utf-8")

    print(f"gate {verdict}: {d['current_rate']:.2f} vs baseline {d['baseline_rate']:.2f}, "
          f"change {d['mean_diff']:+.2f} [{d['low']:+.2f}, {d['high']:+.2f}], "
          f"{len(d['dropped'])} cases dropped -> runs/{run_id}/gate.md")
    for r in reasons:
        print(f"  - {r}")
    return 1 if reasons else 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--run", help="run id under runs/")
    which.add_argument("--latest", action="store_true", help="newest regression run")
    parser.add_argument("--write-baseline", action="store_true")
    args = parser.parse_args()
    run_id = latest_run() if args.latest else args.run
    if args.latest and not args.write_baseline:
        # A fresh checkout holds committed regression runs; never gate an old one by mistake.
        config = json.loads((RUNS / run_id / "config.json").read_text(encoding="utf-8"))
        made_at = str(config.get("commit", "")).removesuffix("-dirty")
        if made_at != git_commit():
            print(f"newest regression run {run_id} was made at commit {made_at}, not "
                  f"{git_commit()}: did the eval step produce a run?")
            sys.exit(2)
    if args.write_baseline:
        write_baseline(run_id)
        return
    sys.exit(gate(run_id))


if __name__ == "__main__":
    main()

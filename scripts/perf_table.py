"""Performance table from performance-suite runs: latency p50/p95 per turn, resolution rate,
cost per resolved conversation.

    uv run python scripts/perf_table.py <run_id> [<run_id> ...]

Reads each run's Inspect log (path in runs/<run_id>/config.json), because per-turn
latencies live in the samples' stored data, not in results.csv. Prints one line per run and
writes the markdown table to runs/<first run_id>/perf_table.md.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from inspect_ai.log import read_eval_log

from evals.common import stats

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs"


def percentile(values: list[float], q: float) -> float:
    """Nearest-rank percentile (q in 0..100); 0 for no values."""
    if not values:
        return 0.0
    ordered = sorted(values)
    rank = max(1, min(len(ordered), round(q / 100 * len(ordered) + 0.5)))
    return ordered[rank - 1]


def run_row(run_id: str) -> dict[str, object]:
    config = json.loads((RUNS / run_id / "config.json").read_text(encoding="utf-8"))
    log = read_eval_log(config["inspect_log"])
    latencies: list[float] = []
    resolved = total = injected = 0
    agent_cost = 0.0
    for sample in log.samples or []:
        data = (sample.store or {}).get("shopdesk") or {}
        latencies += [t["latency_s"] for t in data.get("turns", [])]
        agent_cost += float(data.get("cost_usd") or 0.0)
        injected += sum(1 for c in data.get("tool_calls", [])
                        if isinstance(c.get("result"), dict)
                        and c["result"].get("error") == "internal_error")
        score = next(iter((sample.scores or {}).values()), None)
        total += 1
        resolved += 1 if score is not None and score.value == "C" else 0
    _, low, high = stats.wilson(resolved, total) if total else (0.0, 0.0, 0.0)
    return {
        "run": run_id, "suite": config["suite"], "conversations": total,
        "turns": len(latencies), "p50": percentile(latencies, 50),
        "p95": percentile(latencies, 95), "resolved": resolved,
        "rate": resolved / total if total else 0.0, "low": low, "high": high,
        "agent_cost": agent_cost, "tool_errors": injected,
        "cost_per_resolved": agent_cost / resolved if resolved else float("nan"),
    }


def main(run_ids: list[str]) -> None:
    if not run_ids:
        sys.exit("usage: perf_table.py <run_id> [<run_id> ...]")
    rows = [run_row(r) for r in run_ids]
    lines = ["| Mode | Conversations | Turns | Turn latency p50 | p95 | Tool errors | "
             "Resolution rate (95% CI) | Agent cost | Cost per resolved |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        lines.append(
            f"| {r['suite']} | {r['conversations']} | {r['turns']} | {r['p50']:.1f} s | "
            f"{r['p95']:.1f} s | {r['tool_errors']} | {r['rate']:.2f} "
            f"[{r['low']:.2f}, {r['high']:.2f}] | ${r['agent_cost']:.4f} | "
            f"${r['cost_per_resolved']:.4f} |")
        print(f"{r['suite']}: resolved {r['resolved']}/{r['conversations']}, "
              f"p50 {r['p50']:.1f} s, p95 {r['p95']:.1f} s, ${r['cost_per_resolved']:.4f}/resolved")
    out = RUNS / run_ids[0] / "perf_table.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"table: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main(sys.argv[1:])

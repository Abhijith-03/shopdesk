"""Which samples flipped between two eval runs?

    uv run python scripts/compare_runs.py <run_a> <run_b>

Reads runs/<run>/results.csv for both runs, matches rows by (sample_id, epoch), and prints
the counts plus each flip (pass -> fail, fail -> pass) with links to both transcripts.
The full list is also written to runs/<run_b>/compare_<run_a>.md.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"
MAX_PRINTED = 15  # keep terminal output short; the markdown file has everything


def load(run_id: str) -> dict[tuple[str, str], dict[str, str]]:
    """(sample_id, epoch) -> results.csv row."""
    path = RUNS / run_id / "results.csv"
    if not path.exists():
        raise SystemExit(f"not found: {path}")
    with path.open(encoding="utf-8-sig", newline="") as f:
        return {(r["sample_id"], r["epoch"]): r for r in csv.DictReader(f)}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    a_id, b_id = argv
    a, b = load(a_id), load(b_id)
    common = sorted(set(a) & set(b))
    broke = [k for k in common if a[k]["pass"] == "1" and b[k]["pass"] == "0"]
    fixed = [k for k in common if a[k]["pass"] == "0" and b[k]["pass"] == "1"]

    lines = [f"# {a_id} → {b_id}", "",
             f"Rows compared: {len(common)} (only in A: {len(set(a) - set(b))}, "
             f"only in B: {len(set(b) - set(a))})", "",
             f"Pass → fail: {len(broke)} · Fail → pass: {len(fixed)}", ""]
    for title, keys in (("Pass → fail", broke), ("Fail → pass", fixed)):
        lines += [f"## {title}", ""] if keys else []
        for key in keys:
            sid, epoch = key
            lines.append(f"- {sid} e{epoch}: [A](../{a_id}/{a[key]['transcript']}) · "
                         f"[B]({b[key]['transcript']})")
        lines.append("")
    out = RUNS / b_id / f"compare_{a_id}.md"
    out.write_text("\n".join(lines), encoding="utf-8")

    print(f"compared {len(common)} rows: pass->fail {len(broke)}, fail->pass {len(fixed)}")
    for label, keys in (("pass->fail", broke), ("fail->pass", fixed)):
        for sid, epoch in keys[:MAX_PRINTED]:
            print(f"  {label}: {sid} e{epoch}")
        if len(keys) > MAX_PRINTED:
            print(f"  ... {len(keys) - MAX_PRINTED} more in the report")
    print(f"details: {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

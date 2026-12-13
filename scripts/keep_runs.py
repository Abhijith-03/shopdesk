"""Force-add the run folders listed in runs/keep.txt to git.

`runs/*` is git-ignored so ordinary eval runs never clutter the repository. Runs that a
report links to are listed (one run_id per line) in `runs/keep.txt`; this script stages
them with `git add -f`, after which git keeps tracking them despite the ignore rule.

Usage:  uv run python scripts/keep_runs.py
"""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"


def kept_run_ids() -> list[str]:
    """Return the run ids listed in runs/keep.txt, skipping blanks and comments."""
    keep = RUNS / "keep.txt"
    if not keep.exists():
        return []
    lines = (line.strip() for line in keep.read_text(encoding="utf-8").splitlines())
    return [line for line in lines if line and not line.startswith("#")]


def main() -> None:
    """Stage every kept run folder that exists; report missing ones."""
    added, missing = 0, []
    for run_id in kept_run_ids():
        folder = RUNS / run_id
        if folder.is_dir():
            subprocess.run(["git", "add", "-f", str(folder.relative_to(ROOT))], cwd=ROOT, check=True)
            added += 1
        else:
            missing.append(run_id)
    print(f"kept runs staged: {added}; missing: {len(missing)}")
    for run_id in missing:
        print(f"  missing: {run_id}")


if __name__ == "__main__":
    main()

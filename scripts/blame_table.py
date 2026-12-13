"""Retrieval-versus-generation blame table for one rag_answers run.

    uv run python scripts/blame_table.py <rag_answers_run_id>

Each question falls in one cell:

|                  | answer correct              | answer wrong / no answer   |
| retrieval hit    | OK                          | generation's fault         |
| retrieval miss   | right anyway (prompt rules) | retrieval's fault          |
| did not search   | right anyway (prompt rules) | agent's fault (no search)  |

"Retrieval hit" = a search_policy call returned a labelled chunk. "Did not search" is kept
apart: not calling the tool is the agent's decision, not a retriever failure. Prints the table and
writes runs/<run>/blame.md with the question ids in each cell.
"""

from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"

ROWS = ("hit", "miss", "no search")
CELLS = {
    ("hit", True): "OK",
    ("hit", False): "generation's fault",
    ("miss", True): "right anyway (miss)",
    ("miss", False): "retrieval's fault",
    ("no search", True): "right anyway (no search)",
    ("no search", False): "agent's fault (no search)",
}


def blame(rows: list[dict[str, str]]) -> dict[str, list[str]]:
    """Cell name -> sample ids. Needs the retrieval_hit, answer_correct and tool_calls
    columns of results.csv."""
    out: dict[str, list[str]] = defaultdict(list)
    for r in rows:
        if "search_policy" not in r["tool_calls"]:
            row = "no search"
        else:
            row = "hit" if r["retrieval_hit"] == "1" else "miss"
        out[CELLS[(row, r["answer_correct"] == "1")]].append(r["sample_id"])
    return out


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__.strip().splitlines()[2])
        return 1
    run = RUNS / argv[0]
    with (run / "results.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or "retrieval_hit" not in rows[0]:
        print("This run has no retrieval_hit column (only the rag variant has one).")
        return 1
    cells = blame(rows)
    n = len(rows)
    lines = [f"# Blame table · {run.name}", "", "| | Answer correct | Answer wrong |",
             "| --- | --- | --- |"]
    labels = {"hit": "Retrieval hit", "miss": "Retrieval miss", "no search": "Did not search"}
    for row in ROWS:
        a, b = CELLS[(row, True)], CELLS[(row, False)]
        lines.append(f"| {labels[row]} | {len(cells[a])} ({a}) | {len(cells[b])} ({b}) |")
    lines += ["", f"{n} questions.", ""]
    for name in CELLS.values():
        if cells[name]:
            lines.append(f"- **{name}**: {', '.join(cells[name])}")
    (run / "blame.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[2:7]))
    print(f"details: {(run / 'blame.md').relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

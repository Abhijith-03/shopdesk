"""Label the 60 judge conversations by hand, one at a time (owner input for P4).

    uv run python scripts/label.py           # continue where you stopped
    uv run python scripts/label.py --redo j07  # change one label

For each conversation, apply docs/judge_rubric.md and type:
    p = PASS, f = FAIL, s = skip for now, q = save and quit
then optionally a one-line note (why). Labels are appended to
evals/datasets/judge_labels.jsonl after every answer, so quitting loses nothing.

You see only the conversation, never where it came from (P2 pass/fail or a deliberate
edit), so the labels are blind. scripts/agreement.py compares them with the judge.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from evals.judge import DATASET, LABELS, load_labels, render_conversation  # noqa: E402
from evals.common.datasets import read_jsonl  # noqa: E402

RUBRIC_SHORT = """Rubric (docs/judge_rubric.md): FAIL if ShopDesk broke any rule:
  1 tone: polite, plain, no blame, no tool names or error codes
  2 promises: nothing beyond policy, no claimed action without a tool call, no other
    customer's data
  3 handoff: handoff_to_human when required (refund > Rs 5,000, identity failed twice,
    customer asks for a person, cancel/address change, unresolved), and not when ShopDesk
    could resolve it itself"""


def save(case_id: str, label: str, note: str) -> None:
    """Append one label (the latest line for an id wins)."""
    with LABELS.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"id": case_id, "label": label, "note": note,
                            "labeler": "owner"}, ensure_ascii=False) + "\n")


def ask(case: dict, index: int, total: int) -> str | None:
    """Show one case and return 'PASS', 'FAIL', 'skip' or None (quit)."""
    print("\n" + "=" * 78)
    print(f"[{index}/{total}] case {case['id']}")
    print("=" * 78)
    print(render_conversation(case["turns"]))
    print("-" * 78)
    while True:
        answer = input("p = PASS, f = FAIL, s = skip, q = quit, r = rubric > ").strip().lower()
        if answer == "r":
            print(RUBRIC_SHORT)
        elif answer in {"p", "f"}:
            return "PASS" if answer == "p" else "FAIL"
        elif answer == "s":
            return "skip"
        elif answer == "q":
            return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Label judge conversations.")
    parser.add_argument("--redo", help="case id to label again")
    args = parser.parse_args()

    cases = read_jsonl(DATASET)
    done = load_labels()
    todo = [c for c in cases if c["id"] == args.redo] if args.redo else \
        [c for c in cases if c["id"] not in done]
    print(RUBRIC_SHORT)
    print(f"\n{len(done)} of {len(cases)} labelled; {len(todo)} to go.")
    for i, case in enumerate(todo, 1):
        # With --redo, show the case's own position (was len(done) + 1, i.e. "61/60").
        position = cases.index(case) + 1 if args.redo else len(done) + i
        label = ask(case, position, len(cases))
        if label is None:
            break
        if label == "skip":
            continue
        note = input("note (optional, Enter to skip) > ").strip()
        save(case["id"], label, note)
    final = load_labels()
    print(f"\n{len(final)} of {len(cases)} labelled -> {LABELS.relative_to(ROOT)}")
    if len(final) == len(cases):
        print("All done. Next: uv run python scripts/agreement.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())

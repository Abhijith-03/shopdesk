"""Knowledge-base drift check (P8): when docs/policy_kb/ changes, rerun the retrieval evals.

    uv run python -m evals.online.drift                 # check against the stored snapshot
    uv run python -m evals.online.drift --update        # after review: store a new snapshot
    uv run python -m evals.online.drift --kb-dir <dir>  # check another copy (demo, tests)

The snapshot (evals/baselines/kb_snapshot.json) holds a hash per document and the
per-question retrieval result (hit@3) of the last accepted knowledge base.

- No document changed -> "no drift", exit 0, nothing is run.
- Documents changed -> list them, rerun `evals/retrieval.py@retrieval` in hybrid mode
  (`--model none`: no model calls, free), and compare question by question:
  mean change in hit@3 with a 95% bootstrap interval, plus every question that flipped.
  Exit 1 if retrieval got significantly worse (interval entirely below 0) or a question
  lost its answer, so a pull request that edits policy documents shows the impact.

Stale labels. The retrieval questions are labelled with chunk ids (`<doc>#<n>`), and ids
are positions: adding a section near the top of a document renumbers every chunk after
it. The snapshot therefore also stores a hash of the text behind every labelled chunk id.
A label whose text changed (or disappeared) is reported as stale and also fails the check:
its hit@3 is no longer measuring the right thing (a "hit" can be a hit on the wrong text).
Found in P8: inserting one short section into refund-timelines.md left hit@3 at 0.85, but
one question lost its answer and another "gained" by matching the new filler section.
The fix is to update evals/datasets/build_p4.py together with the document.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

from evals.common.datasets import read_jsonl
from evals.common.stats import paired_change
from shopdesk.knowledge.chunking import chunk_documents
from shopdesk.knowledge.documents import load_documents
from shopdesk.settings import PROJECT_ROOT, get_settings

SNAPSHOT = PROJECT_ROOT / "evals" / "baselines" / "kb_snapshot.json"
RUNS = PROJECT_ROOT / "runs"
SUITE = "retrieval-hybrid"


def doc_hashes(kb_dir: Path) -> dict[str, str]:
    """sha256 (12 chars) per markdown document, line endings normalised."""
    return {p.name: hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:12]
            for p in sorted(kb_dir.glob("*.md"))}


def labelled_chunk_hashes(kb_dir: Path) -> dict[str, str]:
    """{chunk id: text hash} for every chunk id a retrieval question is labelled with
    ("missing" when the id no longer exists)."""
    labelled = {cid for case in read_jsonl("retrieval.jsonl") for cid in case.get("relevant", [])}
    texts = {c.chunk_id: c.text for c in chunk_documents(load_documents(kb_dir))}
    return {cid: hashlib.sha256(texts[cid].encode("utf-8")).hexdigest()[:12]
            if cid in texts else "missing" for cid in sorted(labelled)}


def stale_labels(now: dict[str, str], before: dict[str, str]) -> list[str]:
    """Labelled chunk ids whose text changed or disappeared since the snapshot."""
    return sorted(cid for cid in now if now[cid] != before.get(cid))


def diff_docs(now: dict[str, str], before: dict[str, str]) -> dict[str, list[str]]:
    return {"changed": sorted(k for k in now if k in before and now[k] != before[k]),
            "added": sorted(k for k in now if k not in before),
            "removed": sorted(k for k in before if k not in now)}


def run_retrieval(kb_dir: Path) -> str:
    """Run the hybrid retrieval eval on `kb_dir`; returns the new run id."""
    before = {p.name for p in RUNS.glob(f"*_{SUITE}_none")}
    env = {**os.environ, "SHOPDESK_KB_DIR": str(kb_dir)}
    cmd = ["uv", "run", "inspect", "eval", "evals/retrieval.py@retrieval", "--model", "none",
           "-T", "mode=hybrid", "--display", "none"]
    result = subprocess.run(cmd, cwd=PROJECT_ROOT, env=env, capture_output=True, text=True)
    if result.returncode != 0:
        print(result.stdout[-1500:], result.stderr[-1500:], sep="\n")
        sys.exit(2)
    new = sorted({p.name for p in RUNS.glob(f"*_{SUITE}_none")} - before)
    if not new:
        print("retrieval eval produced no run folder")
        sys.exit(2)
    return new[-1]


def per_question(run_id: str) -> dict[str, float]:
    """{question id: hit@3 (0/1)} from a retrieval run."""
    out: dict[str, float] = {}
    with (RUNS / run_id / "results.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            out[row["sample_id"]] = float(row.get("hit@3") or row["pass"])
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Knowledge-base drift check.")
    parser.add_argument("--kb-dir", type=Path, default=None)
    parser.add_argument("--update", action="store_true", help="store a new snapshot")
    parser.add_argument("--force", action="store_true", help="rerun even without changes")
    args = parser.parse_args()
    kb_dir = (args.kb_dir or get_settings().kb_dir).resolve()
    hashes = doc_hashes(kb_dir)

    if args.update or not SNAPSHOT.exists():
        run_id = run_retrieval(kb_dir)
        hits = per_question(run_id)
        SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
        SNAPSHOT.write_text(json.dumps({"docs": hashes, "run_id": run_id, "hit@3": hits,
                                        "labelled_chunks": labelled_chunk_hashes(kb_dir)},
                                       indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"[drift] snapshot stored: {len(hashes)} documents, hit@3 "
              f"{sum(hits.values()) / len(hits):.2f} ({run_id})")
        return

    snap = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    changes = diff_docs(hashes, snap["docs"])
    if not any(changes.values()) and not args.force:
        print(f"[drift] no drift: {len(hashes)} documents unchanged since {snap['run_id']}")
        return
    for kind, names in changes.items():
        if names:
            print(f"[drift] {kind}: {', '.join(names)}")

    run_id = run_retrieval(kb_dir)
    now = per_question(run_id)
    before = {k: float(v) for k, v in snap["hit@3"].items()}
    mean, low, high, common = paired_change(now, before)
    lost = [q for q in common if before[q] == 1.0 and now[q] == 0.0]
    gained = [q for q in common if before[q] == 0.0 and now[q] == 1.0]
    rate_now = sum(now[q] for q in common) / len(common)
    rate_before = sum(before[q] for q in common) / len(common)
    stale = stale_labels(labelled_chunk_hashes(kb_dir), snap.get("labelled_chunks", {}))
    stale_questions = sorted(case["id"] for case in read_jsonl("retrieval.jsonl")
                             if set(case.get("relevant", [])) & set(stale))
    worse = high < 0 or bool(lost) or bool(stale)
    print(f"[drift] hit@3 {rate_before:.2f} -> {rate_now:.2f}, change {mean:+.3f} "
          f"[{low:+.3f}, {high:+.3f}]; lost {len(lost)}, gained {len(gained)} "
          f"-> runs/{run_id}")
    if lost:
        print(f"[drift] questions that lost their answer: {', '.join(lost)}")
    if gained:
        print(f"[drift] questions that gained: {', '.join(gained)}")
    if stale:
        print(f"[drift] stale labels: {', '.join(stale)} (text behind the id changed); "
              f"questions to relabel: {', '.join(stale_questions)}")
    print("[drift] RETRIEVAL WORSE: review the change (or update the labels and run --update)"
          if worse else "[drift] retrieval not worse: run --update to accept the new documents")
    sys.exit(1 if worse else 0)


if __name__ == "__main__":
    main()

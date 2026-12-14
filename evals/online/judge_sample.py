"""Judge a random sample of replayed conversations with the P4 LLM judge (P8).

    uv run python -m evals.online.judge_sample runs/<ts>_online_<model> --rate 0.2

Online, nobody knows the expected outcome of a real conversation, so quality is judged
on a sample: 20% by default, drawn with a fixed seed (reproducible), skipping
conversations that errored or have no turns. Each verdict (PASS/FAIL plus the judge's
critique) is appended to <run>/scores.jsonl, so judging can be resumed or extended.
The judge is the P4 rubric judge (docs/judge_rubric.md), unchanged.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import random
from pathlib import Path

from evals.judge import judge_verdict
from evals.common.solvers import to_inspect_model
from shopdesk.settings import get_settings


def load_traffic(run: Path) -> list[dict]:
    with (run / "traffic.jsonl").open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def pick_sample(traffic: list[dict], rate: float, seed: int) -> list[dict]:
    """A seeded random sample of judgeable conversations (at least one)."""
    usable = [c for c in traffic if c["turns"] and not c["error"]]
    k = max(1, round(rate * len(usable)))
    return sorted(random.Random(seed).sample(usable, min(k, len(usable))),
                  key=lambda c: c["index"])


async def judge_all(run: Path, rate: float, seed: int, judge_model: str,
                    concurrency: int = 5) -> Path:
    sample = pick_sample(load_traffic(run), rate, seed)
    out = run / "scores.jsonl"
    done = set()
    if out.exists():
        done = {json.loads(line)["index"] for line in out.read_text(encoding="utf-8").splitlines()
                if line.strip()}
    todo = [c for c in sample if c["index"] not in done]
    sem = asyncio.Semaphore(concurrency)

    async def one(conv: dict) -> dict:
        async with sem:
            verdict, critique = await judge_verdict(judge_model, conv["turns"])
        return {"index": conv["index"], "conversation_id": conv["conversation_id"],
                "scenario_id": conv["scenario_id"], "tags": conv["tags"],
                "verdict": verdict, "critique": critique, "judge_model": judge_model}

    results = await asyncio.gather(*(one(c) for c in todo))
    with out.open("a", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    passed = sum(1 for r in results if r["verdict"] == "PASS")
    print(f"[judge] {len(results)} judged now ({len(done)} before): {passed} PASS -> "
          f"{out.as_posix()}")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Judge a sample of replayed traffic.")
    parser.add_argument("run", type=Path)
    parser.add_argument("--rate", type=float, default=0.2)
    parser.add_argument("--seed", type=int, default=3)
    parser.add_argument("--judge-model", default=None)
    args = parser.parse_args()
    model = args.judge_model or to_inspect_model(get_settings().model)
    asyncio.run(judge_all(args.run, args.rate, args.seed, model))


if __name__ == "__main__":
    main()

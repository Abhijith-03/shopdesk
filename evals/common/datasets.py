"""Load JSONL eval datasets into Inspect samples."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from inspect_ai.dataset import MemoryDataset, Sample

from shopdesk.settings import PROJECT_ROOT

DATASETS_DIR = PROJECT_ROOT / "evals" / "datasets"


def read_jsonl(name: str) -> list[dict[str, Any]]:
    path = DATASETS_DIR / name
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load(name: str, *, limit: int | None = None, ids: str | list[str] | None = None,
         tag: str | None = None) -> tuple[MemoryDataset, str]:
    """Samples from `evals/datasets/<name>`, optionally filtered; returns (dataset, version).

    Each case becomes a Sample whose metadata is the whole case, so scorers and the export
    can read `expected`, `trajectory`, `setup`, `scenario` and `tags` from it.
    """
    cases = read_jsonl(name)
    if ids:
        # Inspect turns "-T ids=a,b" into a list; a single id arrives as a string.
        parts = ids if isinstance(ids, list) else ids.split(",")
        wanted = {str(i).strip() for i in parts}
        cases = [c for c in cases if c["id"] in wanted]
    if tag:
        cases = [c for c in cases if tag in c.get("tags", [])]
    if limit:
        cases = cases[:limit]
    samples = [
        Sample(id=c["id"], input=c.get("input") or c["scenario"]["goal"], metadata=c)
        for c in cases
    ]
    version = cases[0].get("dataset_version", "-") if cases else "-"
    return MemoryDataset(samples, name=Path(name).stem), version

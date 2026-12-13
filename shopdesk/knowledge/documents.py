"""Load the markdown policy documents and their front matter.

Each file in docs/policy_kb/ starts with a small front-matter block:

    ---
    id: returns-policy
    title: Returns policy
    status: current            # or: superseded
    superseded_by: ...         # only for superseded documents
    ---

The parser is deliberately tiny (key: value lines) so there is no YAML dependency.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Document:
    """One policy document."""

    doc_id: str
    title: str
    status: str
    body: str
    meta: dict[str, str] = field(default_factory=dict)

    @property
    def superseded(self) -> bool:
        return self.status == "superseded"


def parse_document(text: str, fallback_id: str) -> Document:
    """Split front matter from the body and build a Document."""
    meta: dict[str, str] = {}
    body = text
    if text.startswith("---"):
        _, header, body = text.split("---", 2)
        for line in header.strip().splitlines():
            key, _, value = line.partition(":")
            if key.strip():
                meta[key.strip()] = value.strip()
    return Document(doc_id=meta.get("id", fallback_id), title=meta.get("title", fallback_id),
                    status=meta.get("status", "current"), body=body.strip(), meta=meta)


def load_documents(kb_dir: Path) -> list[Document]:
    """All documents in `kb_dir`, sorted by id (so the order never depends on the OS)."""
    docs = [parse_document(p.read_text(encoding="utf-8"), p.stem)
            for p in sorted(kb_dir.glob("*.md"))]
    ids = [d.doc_id for d in docs]
    if len(ids) != len(set(ids)):
        raise ValueError(f"duplicate document ids in {kb_dir}")
    return sorted(docs, key=lambda d: d.doc_id)

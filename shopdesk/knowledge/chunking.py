"""Split documents into retrievable chunks.

One chunk per "## " section, prefixed with the document title so a chunk still makes
sense on its own ("Electronics returns > Ten-day window: ..."). Sections longer than
`max_words` are split on paragraph boundaries. Chunk ids are stable: `<doc_id>#<n>`,
so eval labels (P4) keep pointing at the same text when unrelated documents change.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from shopdesk.knowledge.documents import Document

MAX_WORDS = 120


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_id: str
    title: str
    section: str
    text: str
    status: str

    @property
    def search_text(self) -> str:
        """What the retrievers index: title, section heading and text."""
        return f"{self.title}. {self.section}. {self.text}"


def _sections(body: str) -> list[tuple[str, str]]:
    """(heading, text) pairs for each '## ' section; text before the first one is dropped
    if it is only the '# Title' line."""
    parts = re.split(r"^## +(.+)$", body, flags=re.MULTILINE)
    sections = []
    intro = re.sub(r"^# .*$", "", parts[0], flags=re.MULTILINE).strip()
    if intro:
        sections.append(("Overview", intro))
    for heading, text in zip(parts[1::2], parts[2::2]):
        if text.strip():
            sections.append((heading.strip(), text.strip()))
    return sections


def _split_long(text: str, max_words: int) -> list[str]:
    """Group paragraphs into pieces of at most `max_words` words (a long paragraph stays whole)."""
    pieces, current = [], []
    for para in [p.strip() for p in text.split("\n\n") if p.strip()]:
        if current and len(" ".join(current + [para]).split()) > max_words:
            pieces.append("\n\n".join(current))
            current = []
        current.append(para)
    if current:
        pieces.append("\n\n".join(current))
    return pieces


def chunk_document(doc: Document, max_words: int = MAX_WORDS) -> list[Chunk]:
    chunks = []
    for heading, text in _sections(doc.body):
        for piece in _split_long(text, max_words):
            chunks.append(Chunk(chunk_id=f"{doc.doc_id}#{len(chunks) + 1}", doc_id=doc.doc_id,
                                title=doc.title, section=heading, text=piece, status=doc.status))
    return chunks


def chunk_documents(docs: list[Document], max_words: int = MAX_WORDS) -> list[Chunk]:
    return [c for d in docs for c in chunk_document(d, max_words)]

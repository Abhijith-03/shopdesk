"""Hybrid policy search: BM25 + embeddings, fused with reciprocal rank fusion (RRF).

RRF score of a chunk = sum over retrievers of 1 / (k + rank), with k = 60. It uses ranks
only, so the two retrievers' scores never need to be on the same scale.

Superseded documents are excluded unless `include_superseded=True` (P4 uses that to show
what goes wrong when an outdated document can be retrieved).
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Literal

from shopdesk.knowledge.bm25 import BM25Index
from shopdesk.knowledge.chunking import Chunk, chunk_documents
from shopdesk.knowledge.documents import Document, load_documents
from shopdesk.knowledge.embeddings import EmbeddingIndex

Mode = Literal["hybrid", "bm25", "embedding"]
RRF_K = 60
CANDIDATES = 20  # how many results each retriever contributes to the fusion


@dataclass(frozen=True)
class SearchHit:
    chunk: Chunk
    score: float
    rank: int


def _ranked(scores: list[float], limit: int) -> list[int]:
    """Indexes of the best `limit` scores, highest first; ties broken by index (stable)."""
    order = sorted(range(len(scores)), key=lambda i: (-scores[i], i))
    return [i for i in order[:limit] if scores[i] > 0]


def rrf(rankings: list[list[int]], k: int = RRF_K) -> dict[int, float]:
    """Reciprocal rank fusion of several rankings (lists of item indexes, best first)."""
    fused: dict[int, float] = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking, start=1):
            fused[item] = fused.get(item, 0.0) + 1.0 / (k + rank)
    return fused


class PolicySearcher:
    """Search over a fixed set of chunks."""

    def __init__(self, chunks: list[Chunk], model_name: str, models_dir: Path,
                 use_embeddings: bool = True) -> None:
        self.chunks = chunks
        texts = [c.search_text for c in chunks]
        self.bm25 = BM25Index(texts)
        self.embeddings = EmbeddingIndex(texts, model_name, models_dir) if use_embeddings \
            else None

    def search(self, query: str, k: int = 3, mode: Mode = "hybrid") -> list[SearchHit]:
        bm25_rank = _ranked(self.bm25.scores(query), CANDIDATES)
        if mode == "bm25" or self.embeddings is None:
            return self._hits(bm25_rank[:k], self.bm25.scores(query))
        emb_scores = self.embeddings.scores(query)
        emb_rank = _ranked(emb_scores, CANDIDATES)
        if mode == "embedding":
            return self._hits(emb_rank[:k], emb_scores)
        fused = rrf([bm25_rank, emb_rank])
        order = sorted(fused, key=lambda i: (-fused[i], i))[:k]
        return [SearchHit(self.chunks[i], round(fused[i], 5), r)
                for r, i in enumerate(order, start=1)]

    def _hits(self, indexes: list[int], scores: list[float]) -> list[SearchHit]:
        return [SearchHit(self.chunks[i], round(scores[i], 5), r)
                for r, i in enumerate(indexes, start=1)]


def build_searcher(kb_dir: Path, model_name: str, models_dir: Path,
                   include_superseded: bool = False,
                   extra_docs: tuple[Document, ...] = ()) -> PolicySearcher:
    """Load, filter and chunk the documents, then index them."""
    docs = [d for d in load_documents(kb_dir) + list(extra_docs)
            if include_superseded or not d.superseded]
    return PolicySearcher(chunk_documents(docs), model_name, models_dir)


@lru_cache(maxsize=4)
def get_searcher(kb_dir: Path, model_name: str, models_dir: Path,
                 include_superseded: bool = False,
                 extra_dir: Path | None = None) -> PolicySearcher:
    """Process-wide cached searcher (indexing takes about a second; do it once)."""
    extra = tuple(load_documents(extra_dir)) if extra_dir else ()
    return build_searcher(kb_dir, model_name, models_dir, include_superseded, extra)

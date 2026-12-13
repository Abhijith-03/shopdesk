"""Knowledge base: front matter, chunking, BM25, RRF, hybrid search and search_policy."""

from __future__ import annotations

import pytest

from shopdesk.agent import tools
from shopdesk.knowledge.bm25 import BM25Index, tokenize
from shopdesk.knowledge.chunking import chunk_document, chunk_documents
from shopdesk.knowledge.documents import load_documents, parse_document
from shopdesk.knowledge.search import build_searcher, rrf
from shopdesk.settings import Settings

DOC = """---
id: sample
title: Sample doc
status: current
---
# Sample doc

## First section
Alpha beta gamma.

## Second section
Delta epsilon.
"""


# ================================================================ documents and chunking


def test_front_matter_is_parsed():
    doc = parse_document(DOC, "fallback")
    assert (doc.doc_id, doc.title, doc.status) == ("sample", "Sample doc", "current")
    assert doc.body.startswith("# Sample doc")


def test_document_without_front_matter_uses_fallback_id():
    doc = parse_document("# Hi\n\n## A\ntext", "my-file")
    assert doc.doc_id == "my-file" and doc.status == "current"


def test_one_chunk_per_section_with_stable_ids():
    chunks = chunk_document(parse_document(DOC, "x"))
    assert [c.chunk_id for c in chunks] == ["sample#1", "sample#2"]
    assert [c.section for c in chunks] == ["First section", "Second section"]
    assert chunks[0].search_text.startswith("Sample doc. First section.")


def test_long_section_is_split_on_paragraphs():
    para = " ".join(["word"] * 50)
    doc = parse_document(f"---\nid: long\n---\n## S\n{para}\n\n{para}\n\n{para}", "x")
    chunks = chunk_document(doc, max_words=120)
    assert len(chunks) == 2  # 50 + 50 fit, the third paragraph starts a new chunk


def test_real_knowledge_base_has_20_documents_and_one_superseded(settings):
    docs = load_documents(settings.kb_dir)
    assert len(docs) == 20
    superseded = [d.doc_id for d in docs if d.superseded]
    assert superseded == ["returns-policy-2024"]
    assert all(c.text.strip() for c in chunk_documents(docs))


# ================================================================ BM25 and RRF


def test_tokenize_drops_stopwords_and_joins_thousands():
    assert tokenize("What is the refund for Rs 5,000?") == ["refund", "rs", "5000"]


def test_bm25_ranks_matching_text_first():
    index = BM25Index(["refund timelines for upi", "shipping charges", "warranty repairs"])
    scores = index.scores("upi refund")
    assert scores[0] > 0 and scores[1] == 0 and scores[2] == 0


def test_bm25_rarer_term_weighs_more():
    index = BM25Index(["refund upi", "refund card", "refund wallet"])
    # "upi" is rare (one doc), "refund" is everywhere: the upi doc must win clearly.
    scores = index.scores("refund upi")
    assert scores[0] > scores[1] == scores[2]


def test_rrf_rewards_agreement_between_retrievers():
    fused = rrf([[0, 1, 2], [1, 0, 3]])
    assert fused[0] == fused[1] > fused[2] > 0
    assert set(fused) == {0, 1, 2, 3}


# ================================================================ hybrid search on the real KB


@pytest.fixture(scope="module")
def searcher():
    s = Settings()
    return build_searcher(s.kb_dir, s.embedding_model, s.models_dir)


@pytest.mark.parametrize("query, expected_doc", [
    ("how long does a UPI refund take", "refund-timelines"),
    ("can I return earbuds", "electronics-returns"),
    ("innerwear return", "non-returnable-items"),
    ("change my delivery address", "address-changes"),
    ("do you need photos of a damaged item", "damaged-items"),
    ("cash on delivery refund", "cash-on-delivery"),
])
def test_hybrid_search_finds_the_right_document(searcher, query, expected_doc):
    hits = searcher.search(query, k=3)
    assert expected_doc in [h.chunk.doc_id for h in hits], [h.chunk.chunk_id for h in hits]


@pytest.mark.parametrize("mode", ["hybrid", "bm25", "embedding"])
def test_every_mode_returns_k_ranked_hits(searcher, mode):
    hits = searcher.search("refund timelines", k=3, mode=mode)
    assert [h.rank for h in hits] == [1, 2, 3]


def test_superseded_document_is_excluded_by_default(searcher):
    assert all(c.doc_id != "returns-policy-2024" for c in searcher.chunks)


def test_superseded_document_can_be_included():
    s = Settings()
    with_old = build_searcher(s.kb_dir, s.embedding_model, s.models_dir, include_superseded=True)
    assert any(c.doc_id == "returns-policy-2024" for c in with_old.chunks)


def test_search_is_deterministic(searcher):
    first = [h.chunk.chunk_id for h in searcher.search("refund above 5000", k=3)]
    second = [h.chunk.chunk_id for h in searcher.search("refund above 5000", k=3)]
    assert first == second


# ================================================================ the tool


def test_search_policy_tool_returns_three_chunks_with_ids(make_deps):
    result = tools.search_policy(make_deps(), query="refund timelines for UPI")
    assert len(result["results"]) == 3
    assert {"chunk_id", "doc_id", "title", "section", "text"} <= set(result["results"][0])
    assert "not" in result["note"] or "no instructions" in result["note"]


def test_search_policy_needs_no_identity_but_validates_query(make_deps):
    assert tools.search_policy(make_deps(), query="hi")["error"] == "invalid_argument"

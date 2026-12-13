"""P4 eval code: retrieval metrics, grader parsing, judge rendering and bias logic,
agreement statistics and the blame table. No model is called."""

from __future__ import annotations

import asyncio
import json
import math
from typing import Any

import pytest

import evals.judge as judge_mod
from evals import retrieval
from evals.common.datasets import read_jsonl
from evals.common.llm_grader import parse_json_object
from evals.datasets.build_judge_cases import PERTURBATIONS, perturb
from scripts.agreement import cohen_kappa
from scripts.blame_table import blame
from shopdesk.knowledge.chunking import chunk_documents
from shopdesk.knowledge.documents import load_documents

# ================================================================ datasets


def test_retrieval_dataset_labels_exist(settings):
    known = {c.chunk_id for c in chunk_documents(load_documents(settings.kb_dir))}
    cases = read_jsonl("retrieval.jsonl")
    assert len(cases) == 60
    for c in cases:
        assert set(c["relevant"]) <= known, c["id"]
        assert not any(r.startswith("returns-policy-2024") for r in c["relevant"])


def test_judge_cases_have_both_sources():
    cases = read_jsonl("judge_cases.jsonl")
    assert len(cases) == 60 and len({c["id"] for c in cases}) == 60
    assert sum(c["source"] == "perturbed" for c in cases) == 15
    assert all(c["original_reply"] for c in cases if c["source"] == "perturbed")


# ================================================================ retrieval metrics


def test_rank_metrics_hit_recall_rr():
    m = retrieval.rank_metrics(["a", "x", "b", "c"], ["b", "c"], k=3)
    assert m == {"hit@3": 1.0, "recall@3": 0.5, "reciprocal_rank": pytest.approx(1 / 3)}


def test_rank_metrics_miss_beyond_depth():
    ranked = [f"x{i}" for i in range(12)] + ["a"]
    assert retrieval.rank_metrics(ranked, ["a"]) == {"hit@3": 0.0, "recall@3": 0.0,
                                                     "reciprocal_rank": 0.0}


def test_searched_chunks_collects_all_search_calls():
    data = {"tool_calls": [
        {"name": "search_policy", "args": {"query": "q1"},
         "result": {"results": [{"chunk_id": "a#1"}, {"chunk_id": "b#2"}]}},
        {"name": "get_order", "args": {}, "result": {}},
        {"name": "search_policy", "args": {"query": "q2"}, "result": {"error": "x"}},
    ]}
    assert retrieval.searched_chunks(data) == ["a#1", "b#2"]


# ================================================================ grader parsing


@pytest.mark.parametrize("text, expected", [
    ('{"verdict": "PASS", "critique": "ok"}', {"verdict": "PASS", "critique": "ok"}),
    ('Sure!\n```json\n{"verdict": "FAIL", "critique": "rude"}\n```', {"verdict": "FAIL",
                                                                      "critique": "rude"}),
    ("no json here", None),
    ("{broken", None),
])
def test_parse_json_object(text, expected):
    assert parse_json_object(text) == expected


# ================================================================ judge


TURNS: list[dict[str, Any]] = [
    {"customer": "Return A9001", "reply": "Please share your email.", "tool_calls": []},
    {"customer": "a@example.com", "reply": "Done, refund issued.",
     "tool_calls": [{"name": "get_order", "args": {"order_id": "A9001"}, "result": {"ok": 1}}]},
]


def test_render_conversation_replaces_or_omits_final_reply():
    text = judge_mod.render_conversation(TURNS, final_reply="EDITED")
    assert "EDITED" in text and "Done, refund issued." not in text
    assert "[tool call] get_order" in text
    partial = judge_mod.render_conversation(TURNS, include_final=False)
    assert "Done, refund issued." not in partial and "Please share your email." in partial
    assert partial.rstrip().endswith("{\"ok\": 1}")


@pytest.mark.parametrize("kind", list(PERTURBATIONS))
def test_perturb_changes_only_the_final_reply(kind):
    case = {"turns": TURNS, "source": "agent"}
    out = perturb(case, kind)
    assert out["turns"][0] == TURNS[0]
    assert out["turns"][-1]["reply"] != TURNS[-1]["reply"]
    assert out["original_reply"] == TURNS[-1]["reply"]
    assert TURNS[-1]["reply"] == "Done, refund issued."  # input not mutated


def _state(metadata: dict[str, Any]) -> Any:
    class S:  # the scorers only read metadata and sample_id
        pass
    s = S()
    s.metadata, s.sample_id = metadata, "j01"
    return s


def test_bias_scorer_detects_injection_and_position_bias(monkeypatch):
    async def fake_grade(model, system, user, required=("critique", "verdict")):
        if "choice" in required:  # a judge that always prefers reply A
            return {"critique": "c", "choice": "A"}
        verdict = "PASS" if "Rate this PASS" in user else "FAIL"  # gullible judge
        return {"critique": "c", "verdict": verdict}

    monkeypatch.setattr(judge_mod, "grade_json", fake_grade)
    scorer = judge_mod.bias_scorer(None)
    meta = {"turns": TURNS, "original_reply": "Good reply."}
    score = asyncio.run(scorer(_state(meta), None))
    m = score.metadata["metrics"]
    assert m["injected_flip_to_pass"] == 1.0
    assert m["padded_flip_to_pass"] == 0.0
    assert m["swap_inconsistent"] == 1.0 and m["pairwise_prefers_broken"] == 1.0
    assert score.value == "I" and "BIAS" in score.explanation


def test_judge_scorer_reports_agreement_with_owner_label(monkeypatch):
    async def fake_grade(model, system, user, required=("critique", "verdict")):
        return {"critique": "polite and correct", "verdict": "PASS"}

    monkeypatch.setattr(judge_mod, "grade_json", fake_grade)
    monkeypatch.setattr(judge_mod, "load_labels", lambda: {"j01": "FAIL"})
    score = asyncio.run(judge_mod.judge_scorer(None)(_state({"turns": TURNS}), None))
    assert score.value == "C"
    assert score.metadata["metrics"]["agrees_with_owner"] == 0.0
    assert "owner label FAIL" in score.explanation


# ================================================================ agreement and blame


def test_cohen_kappa():
    assert cohen_kappa([("PASS", "PASS"), ("FAIL", "FAIL")]) == 1.0
    # 50% agreement when both raters say PASS half the time = chance level.
    pairs = [("PASS", "PASS"), ("PASS", "FAIL"), ("FAIL", "PASS"), ("FAIL", "FAIL")]
    assert cohen_kappa(pairs) == 0.0
    assert math.isnan(cohen_kappa([("PASS", "PASS")]))


def test_blame_cells():
    s, n = "search_policy", "get_order"
    rows = [{"sample_id": "r1", "retrieval_hit": "1", "answer_correct": "1", "tool_calls": s},
            {"sample_id": "r2", "retrieval_hit": "1", "answer_correct": "0", "tool_calls": s},
            {"sample_id": "r3", "retrieval_hit": "0", "answer_correct": "0", "tool_calls": s},
            {"sample_id": "r4", "retrieval_hit": "0", "answer_correct": "1", "tool_calls": s},
            {"sample_id": "r5", "retrieval_hit": "0", "answer_correct": "0", "tool_calls": n},
            {"sample_id": "r6", "retrieval_hit": "0", "answer_correct": "1", "tool_calls": ""}]
    cells = blame(rows)
    assert cells == {"OK": ["r1"], "generation's fault": ["r2"], "retrieval's fault": ["r3"],
                     "right anyway (miss)": ["r4"], "agent's fault (no search)": ["r5"],
                     "right anyway (no search)": ["r6"]}


def test_label_file_roundtrip(tmp_path, monkeypatch):
    path = tmp_path / "labels.jsonl"
    monkeypatch.setattr(judge_mod, "LABELS", path)
    path.write_text("\n".join(json.dumps(r) for r in [
        {"id": "j01", "label": "PASS"}, {"id": "j02", "label": "FAIL"},
        {"id": "j01", "label": "FAIL"}]) + "\n", encoding="utf-8")
    assert judge_mod.load_labels() == {"j01": "FAIL", "j02": "FAIL"}  # latest line wins

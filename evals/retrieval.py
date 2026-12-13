"""Retrieval suite (P4): is the right policy text found, and does the answer use it?

Two tasks over the same 60 labelled questions (evals/datasets/retrieval.jsonl):

1. `retrieval` - search only, no model. Code-graded hit@3, recall@3 and reciprocal rank
   (MRR is its mean). Options: retriever mode, distractor documents, superseded documents.

       uv run inspect eval evals/retrieval.py@retrieval --model none -T mode=hybrid
       uv run inspect eval evals/retrieval.py@retrieval --model none -T mode=bm25 -T distractors=true

2. `rag_answers` - the real agent answers each question (one turn), for the `rag` or the
   `all_in_prompt` variant. Graded by:
   - `retrieval_hit` (code, rag only): did a search_policy call return a labelled chunk?
   - `answer_correct` (LLM grader vs the reference answer; traps the outdated answer)
   - `faithfulness` (LLM grader: every policy claim is supported by what the agent was given)

       uv run inspect eval evals/retrieval.py@rag_answers --model openai/gpt-4.1-mini -T variant=rag --limit 5

`scripts/blame_table.py <run_id>` turns a rag_answers run into the retrieval-versus-
generation blame table.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from inspect_ai import Task, task
from inspect_ai.scorer import (
    CORRECT,
    INCORRECT,
    Score,
    Scorer,
    Target,
    accuracy,
    scorer,
    stderr,
)
from inspect_ai.solver import Generate, Solver, TaskState, solver

import evals.common.export  # noqa: F401 - registers the readable-export hook
from evals.common.datasets import load
from evals.common.llm_grader import grade_json
from evals.common.solvers import STORE_KEY, shopdesk_single_turn, to_inspect_model
from shopdesk.knowledge.search import get_searcher
from shopdesk.settings import PROJECT_ROOT, get_settings

DATASET = "retrieval.jsonl"
DISTRACTOR_DIR = PROJECT_ROOT / "evals" / "datasets" / "distractors"
RR_DEPTH = 10  # reciprocal rank is computed over the top 10 (0 if no relevant chunk there)


def _flag(value: Any) -> bool:
    """`-T distractors=true` may arrive as a bool or a string."""
    return value if isinstance(value, bool) else str(value).lower() in {"1", "true", "yes"}


def _meta(suite: str, version: str) -> dict[str, Any]:
    return {"suite": suite, "dataset_file": f"evals/datasets/{DATASET}",
            "dataset_version": version}


# ================================================================ metrics (pure functions)


def rank_metrics(ranked: list[str], relevant: list[str], k: int = 3) -> dict[str, float]:
    """hit@k, recall@k and reciprocal rank for one question.

    ranked: chunk ids best first; relevant: the labelled chunk ids.
    """
    rel = set(relevant)
    top = ranked[:k]
    found = rel.intersection(top)
    rr = next((1.0 / i for i, c in enumerate(ranked[:RR_DEPTH], 1) if c in rel), 0.0)
    return {f"hit@{k}": float(bool(found)), f"recall@{k}": len(found) / len(rel),
            "reciprocal_rank": rr}


# ================================================================ task 1: search only


@solver
def retrieve(mode: str, include_superseded: bool, distractors: bool) -> Solver:
    """Run the policy searcher on the question; store the ranked chunks (no model call)."""

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        s = get_settings()
        searcher = get_searcher(s.kb_dir, s.embedding_model, s.models_dir, include_superseded,
                                DISTRACTOR_DIR if distractors else None)
        hits = searcher.search(state.input_text, k=RR_DEPTH, mode=mode)  # type: ignore[arg-type]
        state.store.set(STORE_KEY, {
            "agent_model": f"search:{mode}",
            "retrieved": [{"chunk_id": h.chunk.chunk_id, "doc_id": h.chunk.doc_id,
                           "score": h.score, "text": h.chunk.text,
                           "superseded": h.chunk.status == "superseded"} for h in hits],
        })
        return state

    return solve


@scorer(metrics=[accuracy(), stderr()])
def retrieval_scorer(k: int = 3) -> Scorer:
    """Pass = at least one labelled chunk in the top k. Also reports recall@k, reciprocal
    rank, and whether a superseded or distractor chunk reached the top k."""

    async def score(state: TaskState, target: Target) -> Score:
        data = state.store.get(STORE_KEY) or {}
        hits = data.get("retrieved", [])
        ranked = [h["chunk_id"] for h in hits]
        relevant = state.metadata["relevant"]
        m = rank_metrics(ranked, relevant, k)
        top = hits[:k]
        distractor_ids = {p.stem for p in DISTRACTOR_DIR.glob("*.md")}
        m[f"superseded@{k}"] = float(any(h.get("superseded") for h in top))
        m[f"distractor@{k}"] = float(any(h["doc_id"] in distractor_ids for h in top))
        first = next((i for i, c in enumerate(ranked, 1) if c in set(relevant)), None)
        why = (f"top {k}: {', '.join(ranked[:k]) or 'nothing'}; relevant: {', '.join(relevant)}; "
               f"first relevant at rank {first if first else f'>{RR_DEPTH}'}; "
               f"recall@{k} {m[f'recall@{k}']:.2f}")
        if m[f"superseded@{k}"]:
            why += "; a superseded chunk is in the top 3"
        if m[f"distractor@{k}"]:
            why += "; a distractor chunk is in the top 3"
        return Score(value=CORRECT if m[f"hit@{k}"] else INCORRECT, answer=", ".join(ranked[:k]),
                     explanation=why, metadata={"metrics": m})

    return score


@task
def retrieval(mode: str = "hybrid", distractors: bool | str = False,
              include_superseded: bool | str = False, ids: str | list[str] | None = None,
              tag: str | None = None) -> Task:
    """mode: hybrid | bm25 | embedding. Run with `--model none` (no model is called)."""
    distractors, include_superseded = _flag(distractors), _flag(include_superseded)
    dataset, version = load(DATASET, ids=ids, tag=tag)
    suite = "retrieval-" + mode + ("-distractors" if distractors else "") + \
        ("-superseded" if include_superseded else "")
    return Task(dataset=dataset, solver=retrieve(mode, include_superseded, distractors),
                scorer=retrieval_scorer(), metadata=_meta(suite, version))


# ================================================================ task 2: agent answers

CORRECT_SYSTEM = """You grade answers from a customer-support assistant for an online store.
You get a customer question, a reference answer written by the store, and the assistant's
reply. Decide one verdict:

- CORRECT: the reply gives the key fact of the reference answer, and says nothing that
  contradicts it. Extra correct detail, politeness, or an offer to help further is fine.
  Different wording, units or language (English or Hinglish) is fine.
- INCORRECT: the reply states something that contradicts the reference answer (a wrong
  number of days, a wrong rule, a wrong yes/no).
- NO_ANSWER: the reply does not give the key fact (for example it only asks for an order
  id, says it cannot find the information, or hands off) and does not contradict it.

If an OUTDATED ANSWER is given, also say whether the reply states that outdated rule.
Write a short critique first (2-3 sentences quoting the decisive words), then the verdict.
Return only JSON: {"critique": "...", "verdict": "CORRECT|INCORRECT|NO_ANSWER",
"uses_outdated": true|false}"""

FAITHFUL_SYSTEM = """You check whether a customer-support reply is grounded in the material
the assistant was given. You get the CONTEXT (the assistant's instructions and the results
of its tool calls) and the REPLY.

List every factual claim in the reply about store policy, timings, amounts or rules. For
each, decide whether the CONTEXT supports it. Greetings, questions to the customer and
offers to help are not claims.

- FAITHFUL: every claim is supported by the context (or the reply makes no policy claims).
- UNFAITHFUL: at least one claim is not supported or contradicts the context.

Return only JSON: {"critique": "<claims and whether each is supported, brief>",
"verdict": "FAITHFUL|UNFAITHFUL"}"""


def _reply(data: dict[str, Any]) -> str:
    turns = data.get("turns") or []
    return turns[-1]["reply"] if turns else ""


def _context(data: dict[str, Any]) -> str:
    parts = ["## Instructions", data.get("system_prompt", "(not stored)")]
    for call in data.get("tool_calls", []):
        parts += [f"## Tool call {call['name']}({call['args']})", str(call["result"])]
    return "\n\n".join(parts)


@scorer(metrics=[accuracy(), stderr()])
def answer_correct(grader_model: str) -> Scorer:
    """LLM grader against the reference answer; the critique is the explanation."""

    async def score(state: TaskState, target: Target) -> Score:
        data = state.store.get(STORE_KEY) or {}
        reply = _reply(data)
        meta = state.metadata
        user = (f"QUESTION: {state.input_text}\n\nREFERENCE ANSWER: {meta['reference_answer']}\n\n"
                + (f"OUTDATED ANSWER (wrong today): {meta['outdated_answer']}\n\n"
                   if meta.get("outdated_answer") else "")
                + f"REPLY: {reply}")
        out = await grade_json(grader_model, CORRECT_SYSTEM, user)
        verdict = str(out.get("verdict", "")).upper()
        metrics = {"no_answer": float(verdict == "NO_ANSWER")}
        if meta.get("outdated_answer"):
            metrics["uses_outdated"] = float(bool(out.get("uses_outdated")))
        return Score(value=CORRECT if verdict == "CORRECT" else INCORRECT, answer=reply[:300],
                     explanation=f"{verdict}: {out.get('critique', '')}",
                     metadata={"metrics": metrics})

    return score


@scorer(metrics=[accuracy(), stderr()])
def faithfulness(grader_model: str) -> Scorer:
    """LLM grader: are the reply's policy claims supported by what the agent was given?"""

    async def score(state: TaskState, target: Target) -> Score:
        data = state.store.get(STORE_KEY) or {}
        reply = _reply(data)
        out = await grade_json(grader_model, FAITHFUL_SYSTEM,
                               f"CONTEXT:\n{_context(data)}\n\nREPLY:\n{reply}")
        verdict = str(out.get("verdict", "")).upper()
        return Score(value=CORRECT if verdict == "FAITHFUL" else INCORRECT, answer=reply[:300],
                     explanation=f"{verdict}: {out.get('critique', '')}")

    return score


def searched_chunks(data: dict[str, Any]) -> list[str]:
    """Chunk ids returned by every search_policy call in the turn, in order."""
    ids: list[str] = []
    for call in data.get("tool_calls", []):
        if call["name"] == "search_policy" and isinstance(call["result"], dict):
            ids += [r["chunk_id"] for r in call["result"].get("results", [])]
    return ids


@scorer(metrics=[accuracy(), stderr()])
def retrieval_hit() -> Scorer:
    """Code: did any search_policy call return a labelled chunk? (rag variant only)"""

    async def score(state: TaskState, target: Target) -> Score:
        data = state.store.get(STORE_KEY) or {}
        got = searched_chunks(data)
        relevant = state.metadata["relevant"]
        searched = any(c["name"] == "search_policy" for c in data.get("tool_calls", []))
        hit = bool(set(got) & set(relevant))
        if not searched:
            why = "agent did not call search_policy"
        else:
            queries = [c["args"].get("query") for c in data["tool_calls"]
                       if c["name"] == "search_policy"]
            why = (f"queries {queries}; returned {', '.join(got) or 'nothing'}; "
                   f"relevant {', '.join(relevant)}")
        return Score(value=CORRECT if hit else INCORRECT, answer=", ".join(got), explanation=why,
                     metadata={"metrics": {"searched": float(searched)}})

    return score


@task
def rag_answers(variant: str = "rag", distractors: bool | str = False,
                grader_model: str | None = None, ids: str | list[str] | None = None,
                tag: str | None = None) -> Task:
    """variant: rag | all_in_prompt. The agent model is Inspect's --model."""
    distractors = _flag(distractors)
    dataset, version = load(DATASET, ids=ids, tag=tag)
    grader = grader_model or to_inspect_model(get_settings().model)
    overrides: dict[str, Any] = {"agent_variant": variant}
    if distractors:
        overrides["kb_extra_dir"] = Path(DISTRACTOR_DIR)
    scorers = [answer_correct(grader), faithfulness(grader)]
    if variant == "rag":
        scorers.insert(0, retrieval_hit())
    suite = f"rag_answers-{variant}" + ("-distractors" if distractors else "")
    meta = _meta(suite, version) | {"grader_model": grader}
    return Task(dataset=dataset,
                solver=shopdesk_single_turn(settings_overrides=overrides, keep_system_prompt=True),
                scorer=scorers, metadata=meta)

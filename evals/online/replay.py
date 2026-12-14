"""Replay simulated customer traffic through the real API (P8).

    uv run python -m evals.online.replay --n 100              # starts its own server
    uv run python -m evals.online.replay --n 10 --base-url http://localhost:8000

What it does:
1. Copies the seeded database and starts uvicorn on it (or uses --base-url).
2. Runs `--n` conversations, `--concurrency` at a time. Each one takes a scenario from
   evals/datasets/multiturn.jsonl (a seeded shuffle, so the mix is like traffic: refunds,
   refusals, handoffs, pushy and adversarial customers) and lets the LLM user simulator
   talk to /chat until it stops (max 12 turns).
   Each conversation gets its own copies of the orders its scenario mentions (A3000-A3999:
   same customer, item, dates, existing return and refund), and its scenario is rewritten
   to use them. Found in P8: with 100 conversations on the 10 shared edge-case orders, the
   first conversation to refund A9001 made every later A9001 conversation an "already
   refunded" one, and the dashboard's refund rate measured collisions (3%), not the agent.
3. Reads the conversations back **from the server's database** (the `conversations`,
   `refunds` and `handoffs` tables), as a production monitor would: the client only knows
   what it was told, the store knows every tool call and result.
4. Writes runs/<ts>_online_<model>/traffic.jsonl (one conversation per line) and meta.json.

Then: `python -m evals.online.judge_sample <run>` and `python -m evals.online.dashboard <run>`.
Prints one line per 10 conversations and a summary.
"""

from __future__ import annotations

import argparse
import asyncio
import copy
import json
import os
import random
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import httpx
from pydantic_ai import ModelMessagesTypeAdapter

from evals.common.datasets import read_jsonl
from evals.common.simulator import DONE, Scenario, UserSimulator
from evals.common.solvers import to_inspect_model
from shopdesk.agent.agent import history_turns
from shopdesk.agent.state import ConversationState
from shopdesk.api.client import parse_sse
from shopdesk.settings import PROJECT_ROOT, get_settings

RUNS = PROJECT_ROOT / "runs"
MAX_TURNS = 12


@dataclass
class Conversation:
    """One replayed conversation: what the client saw plus what the store recorded."""

    index: int
    scenario_id: str
    tags: list[str]
    conversation_id: str = ""
    turn_latencies: list[float] = field(default_factory=list)
    stopped: list[str] = field(default_factory=list)
    guardrails: list[str] = field(default_factory=list)
    stop_reason: str = "max_turns"
    error: str | None = None
    # Filled from the server's database after the replay:
    turns: list[dict[str, Any]] = field(default_factory=list)
    cost_usd: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
    refunds: list[dict[str, Any]] = field(default_factory=list)
    handoffs: list[dict[str, Any]] = field(default_factory=list)
    returns: list[str] = field(default_factory=list)


# ---------------------------------------------------------------- server (as in load_test.py)


def start_server(db_copy: Path, port: int, log_file: Path) -> subprocess.Popen[bytes]:
    env = {**os.environ, "SHOPDESK_DB_PATH": str(db_copy), "SHOPDESK_TRACING": "none"}
    return subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "shopdesk.api.app:app", "--port", str(port),
         "--log-level", "warning"],
        cwd=PROJECT_ROOT, env=env, stdout=log_file.open("wb"), stderr=subprocess.STDOUT)


async def wait_healthy(base_url: str, seconds: float = 90) -> None:
    deadline = time.perf_counter() + seconds
    async with httpx.AsyncClient(base_url=base_url) as client:
        while time.perf_counter() < deadline:
            try:
                if (await client.get("/health", timeout=2)).status_code == 200:
                    return
            except httpx.HTTPError:
                pass
            await asyncio.sleep(0.5)
    raise RuntimeError(f"server at {base_url} did not become healthy")


# ---------------------------------------------------------------- per-conversation orders

ORDER_ID = re.compile(r"\bA\d{4}\b")


def _next_id(conn: sqlite3.Connection, table: str, prefix: str) -> str:
    top = conn.execute(f"SELECT MAX(CAST(SUBSTR(id, 2) AS INTEGER)) FROM {table}").fetchone()[0]
    return f"{prefix}{(top or 0) + 1:04d}"


def isolate_orders(db: Path, cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Copy each conversation's orders to A3000 + 10*index + j and rewrite its scenario."""
    conn = sqlite3.connect(db)
    out = []
    for i, case in enumerate(cases):
        raw = json.dumps(case["scenario"], ensure_ascii=False)
        mapping = {old: f"A{3000 + 10 * i + j}"
                   for j, old in enumerate(sorted(set(ORDER_ID.findall(raw))))}
        if len(mapping) > 10 or i >= 100:
            raise ValueError("isolate_orders supports 100 conversations of up to 10 orders")
        for old, new in mapping.items():
            conn.execute("INSERT INTO orders SELECT ?, customer_id, item, category, amount_inr, "
                         "status, ordered_at, delivered_at FROM orders WHERE id = ?", (new, old))
            for row in conn.execute("SELECT reason, status, created_at FROM returns "
                                    "WHERE order_id = ?", (old,)).fetchall():
                conn.execute("INSERT INTO returns VALUES (?, ?, ?, ?, ?)",
                             (_next_id(conn, "returns", "R"), new, *row))
            for row in conn.execute("SELECT amount_inr, status, created_at FROM refunds "
                                    "WHERE order_id = ?", (old,)).fetchall():
                conn.execute("INSERT INTO refunds VALUES (?, ?, ?, ?, ?, ?)",
                             (_next_id(conn, "refunds", "F"), new, row[0], f"seed-{new}",
                              row[1], row[2]))
        for old, new in mapping.items():
            raw = re.sub(rf"\b{old}\b", new, raw)
        isolated = copy.deepcopy(case)
        isolated["scenario"] = json.loads(raw)
        isolated["order_map"] = mapping
        out.append(isolated)
    conn.commit()
    conn.close()
    return out


# ---------------------------------------------------------------- one conversation


async def send(client: httpx.AsyncClient, conv: Conversation, text: str, turn_no: int) -> str:
    """POST one customer message; returns the reply (raises on transport errors)."""
    body: dict[str, Any] = {"message": text, "message_id": f"on{conv.index}-{turn_no}"}
    if conv.conversation_id:
        body["conversation_id"] = conv.conversation_id
    started = time.perf_counter()
    async with client.stream("POST", "/chat", json=body, timeout=180) as res:
        if res.status_code != 200:
            raise RuntimeError(f"HTTP {res.status_code}")
        raw = "".join([chunk async for chunk in res.aiter_text()])
    conv.turn_latencies.append(time.perf_counter() - started)
    events = parse_sse(raw)
    conv.conversation_id = conv.conversation_id or events.conversation_id or ""
    done = events.first("done")
    if events.reply is None or done is None:
        raise RuntimeError(f"no reply: {events.first('error')}")
    conv.guardrails += [g for g in done["guardrails"] if not g.endswith(":allow")]
    if done["stopped_reason"]:
        conv.stopped.append(done["stopped_reason"])
    return events.reply


async def run_one(client: httpx.AsyncClient, conv: Conversation, case: dict[str, Any],
                  simulator_model: str, seed: int) -> Conversation:
    simulator = UserSimulator(Scenario.from_dict(case["scenario"]), simulator_model,
                              temperature=0.7, seed=seed)
    chat: list[tuple[str, str]] = []
    try:
        for turn_no in range(MAX_TURNS):
            text = await simulator.next_message(chat)
            if text == DONE:
                conv.stop_reason = "simulator_done"
                break
            reply = await send(client, conv, text, turn_no)
            chat.append((text, reply))
    except Exception as exc:  # noqa: BLE001 - one failed conversation must not stop the replay
        conv.error = f"{type(exc).__name__}: {exc}"[:300]
    return conv


# ---------------------------------------------------------------- read back from the store


def read_back(db: Path, convs: list[Conversation]) -> None:
    """Fill turns, cost, refunds, handoffs and returns from the server's database."""
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    for conv in convs:
        if not conv.conversation_id:
            continue
        row = conn.execute("SELECT state, messages FROM conversations WHERE id = ?",
                           (conv.conversation_id,)).fetchone()
        if row is None:
            continue
        state = ConversationState.from_json(row["state"])
        conv.cost_usd = float(state.totals.get("cost_usd", 0.0))
        conv.input_tokens = int(state.totals.get("input_tokens", 0))
        conv.output_tokens = int(state.totals.get("output_tokens", 0))
        conv.turns = history_turns(ModelMessagesTypeAdapter.validate_json(row["messages"]))
        conv.refunds = [dict(r) for r in conn.execute(
            "SELECT id, order_id, amount_inr, status FROM refunds WHERE idempotency_key LIKE ?",
            (f"refund-{conv.conversation_id}-%",))]
        conv.handoffs = [dict(r) for r in conn.execute(
            "SELECT id, reason, order_id, summary_by FROM handoffs WHERE conversation_id = ?",
            (conv.conversation_id,))]
        conv.returns = sorted({c["args"].get("order_id") for t in conv.turns
                               for c in t["tool_calls"] if c["name"] == "create_return"
                               and isinstance(c.get("result"), dict)
                               and "error" not in c["result"]})
    conn.close()


# ---------------------------------------------------------------- main


async def replay(args: argparse.Namespace) -> Path:
    settings = get_settings()
    cases = read_jsonl("multiturn.jsonl")
    rng = random.Random(args.seed)
    picks = [cases[i % len(cases)] for i in range(args.n)]
    rng.shuffle(picks)
    simulator_model = args.simulator_model or to_inspect_model(settings.model)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")  # run folder name only, not logic
    out = RUNS / f"{stamp}_online_{settings.model.split(':')[-1]}"
    out.mkdir(parents=True, exist_ok=True)

    tmp = Path(tempfile.mkdtemp(prefix="shopdesk-online-"))
    db = tmp / "shopdesk.db"
    shutil.copy(settings.db_path, db)
    if not args.shared_orders:
        picks = isolate_orders(db, picks)
    server = None
    base_url = args.base_url
    if not base_url:
        base_url = f"http://127.0.0.1:{args.port}"
        server = start_server(db, args.port, out / "server.log")
    try:
        await wait_healthy(base_url)
        print(f"[online] server ready, {args.n} conversations, {args.concurrency} at a time")
        convs = [Conversation(i, c["id"], c.get("tags", [])) for i, c in enumerate(picks)]
        sem = asyncio.Semaphore(args.concurrency)
        done_count = 0
        started = time.perf_counter()

        async with httpx.AsyncClient(base_url=base_url) as client:
            async def guarded(conv: Conversation, case: dict[str, Any]) -> None:
                nonlocal done_count
                async with sem:
                    await run_one(client, conv, case, simulator_model, seed=args.seed * 1000 + conv.index)
                done_count += 1
                if done_count % 10 == 0:
                    print(f"[online] {done_count}/{args.n} done")

            await asyncio.gather(*(guarded(cv, cs) for cv, cs in zip(convs, picks)))
        elapsed = time.perf_counter() - started
    finally:
        if server:
            server.terminate()
            server.wait(timeout=30)

    if not args.base_url:
        read_back(db, convs)
    with (out / "traffic.jsonl").open("w", encoding="utf-8") as f:
        for conv in convs:
            f.write(json.dumps(asdict(conv), ensure_ascii=False, default=str) + "\n")
    meta = {"n": args.n, "concurrency": args.concurrency, "seed": args.seed,
            "agent_model": settings.model, "simulator_model": simulator_model,
            "base_url": base_url, "elapsed_s": round(elapsed, 1),
            "read_back_from_db": not args.base_url, "shared_orders": args.shared_orders,
            "errors": sum(1 for c in convs if c.error)}
    (out / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    cost = sum(c.cost_usd for c in convs)
    print(f"[online] {args.n} conversations in {elapsed:.0f} s, {meta['errors']} errors, "
          f"agent cost ${cost:.3f} -> {out.relative_to(PROJECT_ROOT)}")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Replay simulated traffic through /chat.")
    parser.add_argument("--n", type=int, default=100)
    parser.add_argument("--concurrency", type=int, default=5)
    parser.add_argument("--seed", type=int, default=11)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--base-url", default=None,
                        help="use a running server (no read-back from its database)")
    parser.add_argument("--simulator-model", default=None)
    parser.add_argument("--shared-orders", action="store_true",
                        help="all conversations use the seeded orders (state collides)")
    asyncio.run(replay(parser.parse_args()))


if __name__ == "__main__":
    main()

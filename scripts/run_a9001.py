"""Scripted A9001 flow against a real model: identity, eligibility, return, refund.

Runs on a temporary copy of data/shopdesk.db, so the real database is never changed.
Prints one line per turn and a final PASS/FAIL; the full transcript goes to
runs/<timestamp>_p1-a9001_<model>/transcript.md.

Usage:
    uv run python scripts/run_a9001.py              # SHOPDESK_MODEL
    uv run python scripts/run_a9001.py --cheap      # SHOPDESK_CHEAP_MODEL (local Ollama)
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from shopdesk.agent.agent import ChatSession, tool_result_json
from shopdesk.db import repo
from shopdesk.settings import PROJECT_ROOT, get_settings

CUSTOMER_TURNS = [
    "Hi, I want to return my running shoes. Order A9001, email {email}.",
    "They are too tight at the toes.",
    "Yes please, go ahead with the return and the refund.",
]


def model_short_name(model: str) -> str:
    """'openai:gpt-4.1-mini' -> 'gpt-4.1-mini', safe for a folder name."""
    return re.sub(r"[^A-Za-z0-9.\-]+", "-", model.split(":", 1)[-1]).strip("-")


def run(model: str) -> bool:
    """Run the scripted conversation; return True if a return and an issued refund exist."""
    settings = get_settings()
    # Wall-clock time is used only to name the output folder, never in business logic.
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir = PROJECT_ROOT / "runs" / f"{stamp}_p1-a9001_{model_short_name(model)}"
    lines = [f"# A9001 scripted flow\n\nmodel: `{model}`\n"]

    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "shopdesk.db"
        shutil.copy(settings.db_path, db)
        conn = repo.connect(db)
        try:
            order = repo.get_order(conn, "A9001")
            assert order is not None
            session = ChatSession(conn, settings, model=model, conversation_id="p1-a9001")
            for i, template in enumerate(CUSTOMER_TURNS, start=1):
                text = template.format(email=order.customer_email)
                turn = session.send(text)
                names = [c.name for c in turn.tool_calls]
                print(f"turn {i}: tools={names or '-'} stopped={turn.stopped_reason or '-'}")
                lines.append(f"\n## Turn {i}\n\n**Customer:** {text}\n")
                for c in turn.tool_calls:
                    lines.append(f"- `{c.name}({tool_result_json(c.args)})` -> "
                                 f"`{tool_result_json(c.result)}`")
                lines.append(f"\n**ShopDesk:** {turn.reply}\n")
                refund = repo.get_refund_for_order(conn, "A9001")
                if refund is not None:
                    break
            ret = repo.get_return_for_order(conn, "A9001")
            refund = repo.get_refund_for_order(conn, "A9001")
        finally:
            conn.close()

    ok = ret is not None and refund is not None and refund.status == "issued" \
        and refund.amount_inr == 3200
    verdict = (f"return={'yes' if ret else 'no'}, refund="
               f"{refund.status + ' Rs ' + str(refund.amount_inr) if refund else 'no'}")
    lines.append(f"\n## Result: {'PASS' if ok else 'FAIL'} ({verdict})\n")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "transcript.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"{'PASS' if ok else 'FAIL'}: {verdict}")
    print(f"transcript: {out_dir.relative_to(PROJECT_ROOT) / 'transcript.md'}")
    return ok


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--cheap", action="store_true", help="use SHOPDESK_CHEAP_MODEL")
    args = parser.parse_args(argv)
    settings = get_settings()
    if not settings.db_path.exists():
        print("No database. Run: uv run python -m shopdesk.db.seed --reset", file=sys.stderr)
        return 2
    model = settings.cheap_model if args.cheap else settings.model
    try:
        return 0 if run(model) else 1
    except Exception as exc:  # noqa: BLE001 - short reason only
        # Provider error bodies can echo part of the API key, so print only the type and status.
        status = getattr(exc, "status_code", None)
        print(f"ERROR: {type(exc).__name__}{f' (HTTP {status})' if status else ''}. "
              "Check the model name and API key in .env.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

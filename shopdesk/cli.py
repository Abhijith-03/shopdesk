"""Interactive chat with ShopDesk in the terminal.

    uv run python -m shopdesk.cli                     # hosted model (SHOPDESK_MODEL)
    uv run python -m shopdesk.cli --cheap             # local model (SHOPDESK_CHEAP_MODEL)
    uv run python -m shopdesk.cli --conversation conv-123   # resume a saved conversation

Tool calls are printed in a dim colour so you can see what the agent did behind each reply.
Type "exit" or press Ctrl+C to quit.
"""

from __future__ import annotations

import argparse
import os
import sys

from shopdesk.agent.agent import ChatSession, tool_result_json
from shopdesk.agent.prompts import PROMPT_VERSION
from shopdesk.db import repo
from shopdesk.settings import get_settings

DIM, BOLD, RESET = "\x1b[2m", "\x1b[1m", "\x1b[0m"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Chat with ShopDesk.")
    parser.add_argument("--cheap", action="store_true", help="use SHOPDESK_CHEAP_MODEL")
    parser.add_argument("--model", help="override the model string, e.g. openai:gpt-4.1-mini")
    parser.add_argument("--conversation", help="resume this conversation id")
    args = parser.parse_args(argv)

    settings = get_settings()
    if not settings.db_path.exists():
        print("No database yet. Run: uv run python -m shopdesk.db.seed --reset", file=sys.stderr)
        return 1
    if os.name == "nt":
        os.system("")  # enables ANSI colours in older Windows consoles

    model = args.model or (settings.cheap_model if args.cheap else settings.model)
    conn = repo.connect(settings.db_path)
    session = ChatSession(conn, settings, model=model, conversation_id=args.conversation)
    print(f"{BOLD}ShopDesk{RESET} {DIM}model={model} prompt={PROMPT_VERSION} "
          f"conversation={session.conversation_id} today={settings.reference_date}{RESET}")
    print("Type 'exit' to quit.\n")

    try:
        while True:
            text = input(f"{BOLD}you>{RESET} ").strip()
            if not text:
                continue
            if text.lower() in {"exit", "quit"}:
                break
            turn = session.send(text)
            for call in turn.tool_calls:
                print(f"{DIM}  -> {call.name}({tool_result_json(call.args)})")
                print(f"     {tool_result_json(call.result)}{RESET}")
            for g in turn.guardrails:
                if g["action"] != "allow":
                    print(f"{DIM}  [guard {g['stage']}: {g['action']} {', '.join(g['reasons'])}]{RESET}")
            print(f"{BOLD}shopdesk>{RESET} {turn.reply}")
            print(f"{DIM}  [{turn.requests} model calls, {turn.input_tokens}+{turn.output_tokens} "
                  f"tokens{', stopped: ' + turn.stopped_reason if turn.stopped_reason else ''}]"
                  f"{RESET}\n")
    except (KeyboardInterrupt, EOFError):
        print()
    finally:
        conn.close()
    print(f"{DIM}Conversation saved as {session.conversation_id}{RESET}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

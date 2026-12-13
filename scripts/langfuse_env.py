"""Generate Langfuse project keys and a user password for the self-hosted stack.

Writes infra/langfuse/.env (git-ignored) and prints the lines to add to the project's
.env. Refuses to overwrite an existing file, so keys stay stable once Langfuse has used them.

    uv run python scripts/langfuse_env.py
"""

from __future__ import annotations

import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "infra" / "langfuse" / ".env"


def main() -> int:
    if TARGET.exists():
        print(f"{TARGET.relative_to(ROOT)} already exists; delete it first to regenerate.")
        return 1
    public = f"pk-lf-{secrets.token_hex(16)}"
    secret = f"sk-lf-{secrets.token_hex(24)}"
    password = secrets.token_urlsafe(18)
    TARGET.write_text(
        f"SHOPDESK_LANGFUSE_PUBLIC_KEY={public}\n"
        f"SHOPDESK_LANGFUSE_SECRET_KEY={secret}\n"
        f"SHOPDESK_LANGFUSE_USER_PASSWORD={password}\n",
        encoding="utf-8",
    )
    print(f"wrote {TARGET.relative_to(ROOT)}")
    print("Add to the project .env (copy the secret key from that file):")
    print("  SHOPDESK_TRACING=langfuse")
    print("  SHOPDESK_LANGFUSE_HOST=http://localhost:3000")
    print("  SHOPDESK_LANGFUSE_PROJECT_ID=shopdesk")
    print("  SHOPDESK_LANGFUSE_SECRET_KEY=<SHOPDESK_LANGFUSE_SECRET_KEY from infra/langfuse/.env>")
    return 0


if __name__ == "__main__":
    sys.exit(main())

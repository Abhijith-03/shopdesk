# ShopDesk

A customer-support agent for a small online store (orders, returns, refunds), built with
Pydantic AI, plus an eval suite. See `CLAUDE.md` for the full brief and `docs/STUDY.md`
for a guided tour.

## Quick start (PowerShell)

```powershell
uv sync
Copy-Item .env.example .env      # then fill in a model API key
uv run python -m shopdesk.db.seed --reset
uv run pytest
uv run python -m shopdesk.cli
```

Status: P1 (agent core) built. Headline numbers will be added at the end of P9.

# Self-hosted Langfuse for ShopDesk traces

ShopDesk exports OpenTelemetry spans. With `SHOPDESK_TRACING=langfuse` they go to a local
Langfuse; with `SHOPDESK_TRACING=jsonl` they go to `logs/traces/spans.jsonl` instead.

**Resources:** the Langfuse stack runs 7 containers (web, worker, AI gateway, Postgres,
ClickHouse, Redis, MinIO). Langfuse's docs recommend 4 cores and 16 GiB of RAM. On a
smaller machine, use the JSONL exporter and `scripts/trace_summary.py`.

## Setup (PowerShell, from the repository root)

1. Get the official compose file, pinned to a release tag, next to this README:

   ```powershell
   Invoke-WebRequest https://raw.githubusercontent.com/langfuse/langfuse/<tag>/docker-compose.yml -OutFile infra\langfuse\docker-compose.yml
   ```

   Check that its web service is named `langfuse-web` (the override in this folder targets
   that name), and change every secret it marks `# CHANGEME`.

2. Generate the project keys and user password:

   ```powershell
   uv run python scripts/langfuse_env.py
   ```

   This writes `infra\langfuse\.env` (read by Compose) and prints the lines to add to the
   project's `.env`. It never prints the secret key itself.

3. Start the stack and wait for it to be healthy:

   ```powershell
   docker compose -f infra\langfuse\docker-compose.yml -f infra\langfuse\docker-compose.override.yml --env-file infra\langfuse\.env up -d
   ```

   ```powershell
   curl.exe -sf http://localhost:3000/api/public/health
   ```

4. Set `SHOPDESK_TRACING=langfuse` in `.env`, chat with `uv run python -m shopdesk.cli`,
   and open http://localhost:3000 (user `owner@shopdesk.local`, password from
   `infra\langfuse\.env`).

## How ShopDesk sends spans

- Endpoint: `<SHOPDESK_LANGFUSE_HOST>/api/public/otel/v1/traces` (OTLP over HTTP).
- Headers: `Authorization: Bearer <secret key>`, `langfuse-project-id: shopdesk`,
  `x-langfuse-ingestion-version: 4` (real-time ingestion).
- Langfuse maps `gen_ai.*` attributes (model, tokens, cost) and the `langfuse.*` attributes
  that `shopdesk/tracing.py` sets (session id, trace metadata, observation type).

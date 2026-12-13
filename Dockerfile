# ShopDesk API image.
#   docker compose up --build        (see docker-compose.yml)
#
# Only the service is installed (no eval or dev packages: uv sync --no-default-groups).
# The fake database is seeded and the embedding model downloaded at build time, so the
# container starts without network access to Hugging Face. Secrets come from the
# environment at run time, never from the image (.env is excluded by .dockerignore).

FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.15 /uv /bin/uv

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

# 1. Dependencies only (cached until pyproject.toml or uv.lock change).
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-default-groups --no-install-project

# 2. The project itself, then the seeded database and the embedding model.
COPY shopdesk ./shopdesk
COPY docs ./docs
RUN uv sync --frozen --no-default-groups \
 && python -m shopdesk.db.seed --reset \
 && python -c "from shopdesk.settings import get_settings as g; from shopdesk.knowledge.embeddings import load_model; s = g(); load_model(s.embedding_model, s.models_dir)"

# 3. Run as an unprivileged user.
RUN useradd --create-home --uid 10001 shopdesk && chown -R shopdesk /app/data
USER shopdesk

EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2).status == 200 else 1)"

CMD ["uvicorn", "shopdesk.api.app:app", "--host", "0.0.0.0", "--port", "8000"]

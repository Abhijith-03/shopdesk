#!/usr/bin/env bash
# Run the CI workflow's steps locally on a fresh clone of one branch (P7).
#
#   bash scripts/ci_local.sh main
#   bash scripts/ci_local.sh demo/bad-prompt
#
# Mirrors .github/workflows/evals.yml: fresh checkout (no .env, no data/), uv sync --frozen,
# seed, pytest WITHOUT an API key, then the regression suite and the gate WITH the key.
# Only OPENAI_API_KEY is read from this repo's .env, standing in for the GitHub secret; it
# is never printed. Costs about $0.20 per run. Prints one line per step; the full output of
# each step goes to <clone>/ci_logs/.
# Exit code: the gate's (0 pass, 1 fail, 2 could not gate), or the first failing step's.

set -uo pipefail

BRANCH="${1:?usage: ci_local.sh <branch>}"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
WORK="${TMPDIR:-${TEMP:-/tmp}}/shopdesk-ci-${BRANCH//\//-}"
MODEL="${CI_EVAL_MODEL:-openai/gpt-4.1-mini}"

rm -rf "$WORK"
git clone --quiet --branch "$BRANCH" "$REPO" "$WORK" || exit 1
mkdir -p "$WORK/ci_logs"
cd "$WORK" || exit 1
echo "[ci] $BRANCH at $(git rev-parse --short HEAD) in $WORK"

step() {  # step <name> <command...>: run quietly, log to a file, stop on failure
    local name="$1"; shift
    if "$@" > "ci_logs/$name.log" 2>&1; then
        echo "[ci] $name: ok"
    else
        local code=$?
        echo "[ci] $name: FAILED (exit $code), see $WORK/ci_logs/$name.log"
        exit "$code"
    fi
}

# --- job "tests": no API key, like a pull request runner without secrets in this job
step install uv sync --frozen
step seed uv run python -m shopdesk.db.seed --reset
step pytest env -u OPENAI_API_KEY uv run pytest -q

# --- job "regression": the key comes from the secret
OPENAI_API_KEY="$(grep -E '^OPENAI_API_KEY=' "$REPO/.env" | head -1 | cut -d= -f2- | tr -d '\r"'"'")"
export OPENAI_API_KEY
if [ -z "$OPENAI_API_KEY" ]; then echo "[ci] no OPENAI_API_KEY in $REPO/.env"; exit 1; fi
step regression uv run inspect eval evals/regression.py --model "$MODEL" --display none

uv run python scripts/ci_gate.py --latest
status=$?
echo "[ci] gate exit $status (0 pass, 1 fail); report: $(ls -d "$WORK"/runs/*_regression_* | tail -1)/gate.md"
exit $status

"""Shared eval code: sandboxed DB, solvers, user simulator, scorers, stats, readable export."""

from shopdesk.settings import get_settings as _get_settings

# Load the project .env (override=True) as soon as any suite is imported. LLM graders and
# the user simulator call models through Inspect, which reads OPENAI_API_KEY straight from
# the environment; without this, a stale key in the OS environment wins in suites that
# never call get_settings() themselves (the P4 judge failed with a 401 that way).
_get_settings()

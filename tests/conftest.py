"""Shared fixtures: every test gets its own freshly seeded SQLite file."""

from __future__ import annotations

import sqlite3
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

from shopdesk.agent import tools
from shopdesk.agent.deps import Deps
from shopdesk.agent.state import ConversationState
from shopdesk.db import repo, seed
from shopdesk.settings import Settings


@pytest.fixture
def anyio_backend() -> str:
    """Async tests (marked anyio) run on asyncio only."""
    return "asyncio"


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    """Path to a freshly seeded database in a temp folder."""
    path = tmp_path / "shopdesk.db"
    seed.seed(path).close()
    return path


@pytest.fixture
def conn(db_path: Path) -> Iterator[sqlite3.Connection]:
    connection = repo.connect(db_path)
    yield connection
    connection.close()


@pytest.fixture
def settings(db_path: Path) -> Settings:
    # Handoff summaries call a model after the turn; the scripted test models do not
    # expect that call, so it is off here and tested on its own (test_p5_*).
    return Settings(db_path=db_path, handoff_summaries=False)


@pytest.fixture
def make_deps(conn: sqlite3.Connection, settings: Settings) -> Callable[..., Deps]:
    """Build Deps for a new conversation; pass settings overrides as keyword arguments."""

    def _make(conversation_id: str = "conv-test", **overrides: object) -> Deps:
        s = settings.model_copy(update=overrides) if overrides else settings
        return Deps(conn=conn, state=ConversationState(conversation_id), settings=s)

    return _make


def email_for(conn: sqlite3.Connection, order_id: str) -> str:
    """The real email on an order, read from the seeded database."""
    order = repo.get_order(conn, order_id)
    assert order is not None, order_id
    return order.customer_email


def verify(deps: Deps, order_id: str) -> tools.ToolResult:
    """Verify the customer of `order_id` in this conversation; fail the test if it does not work."""
    result = tools.get_order(deps, order_id=order_id, email=email_for(deps.conn, order_id))
    assert "error" not in result, result
    return result


def count(conn: sqlite3.Connection, table: str, where: str = "1=1", *params: object) -> int:
    (n,) = conn.execute(f"SELECT COUNT(*) FROM {table} WHERE {where}", params).fetchone()
    return int(n)

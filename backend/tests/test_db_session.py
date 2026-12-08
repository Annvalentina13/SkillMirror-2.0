"""Tests for SQLAlchemy session infrastructure."""

from unittest.mock import MagicMock

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.engine import get_engine
from app.db.session import (
    build_session_factory,
    get_session_factory,
    get_db,
)


def test_session_factory_binding():
    engine = get_engine()
    factory = build_session_factory(engine)

    assert factory.kw["bind"] is engine


def test_session_factory_configuration():
    factory = build_session_factory(get_engine())

    assert factory.kw["autoflush"] is False
    assert factory.kw["expire_on_commit"] is False


def test_session_factory_is_cached():
    assert get_session_factory() is get_session_factory()


def test_sessions_are_independent():
    factory = get_session_factory()

    with factory() as first:
        with factory() as second:
            assert isinstance(first, Session)
            assert isinstance(second, Session)
            assert first is not second


def test_session_is_created_lazily():
    engine = get_engine()
    factory = get_session_factory()
    before = engine.pool.checkedout()

    with factory():
        assert engine.pool.checkedout() == before


def test_dependency_closes_session(monkeypatch):
    session = MagicMock(spec=Session)
    context = MagicMock()
    context.__enter__.return_value = session
    context.__exit__.return_value = False

    factory = MagicMock(return_value=context)

    monkeypatch.setattr(
        "app.db.session.get_session_factory",
        lambda: factory,
    )

    dependency = get_db()

    assert next(dependency) is session

    with pytest.raises(StopIteration):
        next(dependency)

    context.__exit__.assert_called_once()
    session.commit.assert_not_called()


def test_dependency_rolls_back_on_error(monkeypatch):
    session = MagicMock(spec=Session)
    context = MagicMock()
    context.__enter__.return_value = session
    context.__exit__.return_value = False

    factory = MagicMock(return_value=context)

    monkeypatch.setattr(
        "app.db.session.get_session_factory",
        lambda: factory,
    )

    dependency = get_db()
    next(dependency)

    with pytest.raises(RuntimeError, match="Test failure"):
        dependency.throw(RuntimeError("Test failure"))

    session.rollback.assert_called_once()
    session.commit.assert_not_called()
    context.__exit__.assert_called_once()

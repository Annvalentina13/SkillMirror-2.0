"""SQLAlchemy database session management."""

from collections.abc import Generator
from functools import lru_cache

from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.db.engine import get_engine


def build_session_factory(
    engine: Engine,
) -> sessionmaker[Session]:
    """Create a session factory bound to the supplied engine."""

    return sessionmaker(
        bind=engine,
        class_=Session,
        autoflush=False,
        expire_on_commit=False,
    )


@lru_cache(maxsize=1)
def get_session_factory() -> sessionmaker[Session]:
    """Return the cached application session factory."""

    return build_session_factory(get_engine())


def get_db() -> Generator[Session, None, None]:
    """Provide a database session with rollback and cleanup."""

    with get_session_factory()() as session:
        try:
            yield session
        except Exception:
            session.rollback()
            raise

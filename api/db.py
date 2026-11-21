"""PostgreSQL connection and SQLAlchemy unit-of-work dependencies."""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from api.settings import DATABASE_URL


class Base(DeclarativeBase):
    """Common declarative metadata used by all domain model modules."""


if not DATABASE_URL.startswith("postgresql"):
    raise RuntimeError(
        "The coursework requires PostgreSQL; SQLite is not supported."
    )

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(
    bind=engine, expire_on_commit=False, autoflush=True
)


def get_db() -> Generator[Session, None, None]:
    """A request owns its session; handlers explicitly commit successful writes."""
    with SessionLocal() as session:
        try:
            yield session
        except Exception:
            session.rollback()
            raise

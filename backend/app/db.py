"""Database setup: one engine, one session factory, one Base class.

Every other file imports from here, so there is exactly one place that
knows *which* database we talk to.
"""
import os
from collections.abc import Iterator

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# Read variables from a local .env file if one exists (it is git-ignored).
load_dotenv()

# Default to a SQLite file next to wherever you run the app (backend/hcp.db).
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./hcp.db")

# The engine is the connection pool to the database.
# check_same_thread=False is a SQLite-only setting: FastAPI may serve one
# request across threads, and SQLite refuses that by default.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)

# A "session" is one unit of work (a conversation with the DB).
# expire_on_commit=False lets us keep reading objects after we commit.
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """All models inherit from this so SQLAlchemy can find their tables."""


def get_session() -> Iterator[Session]:
    """FastAPI dependency: open a session per request, always close it."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

import os
from collections.abc import Iterator

import cv_agent.models.db  # noqa: F401  (registers the tables on SQLModel.metadata)

from dotenv import load_dotenv
from sqlalchemy import event
from sqlmodel import Session, SQLModel, create_engine


load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///db.sqlite3")

engine = create_engine(DATABASE_URL)

if engine.dialect.name == "sqlite":
    @event.listens_for(engine, "connect")
    def _enable_foreign_keys(dbapi_connection, _connection_record):
        # SQLite ignores foreign keys (and ondelete="CASCADE") unless this is set per connection
        dbapi_connection.execute("PRAGMA foreign_keys=ON")


def init_db() -> None:
    """Create all tables that don't exist yet. Replace with Alembic migrations once the schema settles."""
    SQLModel.metadata.create_all(engine)


def get_session() -> Iterator[Session]:
    """Yield a session; use as a FastAPI dependency (Depends(get_session)).
    In scripts and agents, use `with Session(engine) as session:` directly."""
    with Session(engine) as session:
        yield session

if __name__ == "__main__":
    init_db()
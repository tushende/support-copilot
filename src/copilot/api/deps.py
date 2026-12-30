"""Day 13 Lab 4: dependencies = what a route needs, created per request by FastAPI.

    def read_ticket(ticket_no: str, db: DbSession): ...

FastAPI sees DbSession, calls get_db(), passes the session in, and after the response is sent it
continues get_db() after the 'yield', which closes the session. A test replaces get_db with one that
yields a session on an in-memory SQLite database (app.dependency_overrides), so no PostgreSQL is needed.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from ..db.base import SessionLocal
from .settings import Settings, get_settings


def get_db() -> Iterator[Session]:
    with SessionLocal() as session:  # one session (one conversation with the database) per request
        yield session  # the route runs here; afterwards the 'with' closes the session


DbSession = Annotated[Session, Depends(get_db)]
AppSettings = Annotated[Settings, Depends(get_settings)]

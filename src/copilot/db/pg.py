"""Day 11: plain PostgreSQL connections with psycopg, for the SQL lab scripts.

SQLAlchemy URLs look like   postgresql+psycopg://user:pw@host:5432/copilot
psycopg wants               postgresql://user:pw@host:5432/copilot
"""

from __future__ import annotations

from typing import Any
from urllib.parse import urlsplit, urlunsplit

from .. import config

HELP = """Could not connect to PostgreSQL at {where}.
Check:
  1. Is the database running?
       Route A (Docker):  docker compose -f docker/docker-compose.dev.yml up -d     then: docker ps
       Route B (installed): Windows: Services app -> postgresql-x64-16 -> Running.  Mac: Postgres.app is open.
  2. Is DATABASE_URL in .env right? (user, password, port 5432 or 5433)
  3. Route B only: did you create the copilot user once?  python scripts/db_setup.py --create-user
The error was: {error}"""


def plain_url(url: str | None = None) -> str:
    """The DATABASE_URL without '+psycopg', which psycopg itself does not understand."""
    return (url or config.DATABASE_URL).replace("postgresql+psycopg://", "postgresql://", 1)


def url_for(dbname: str, url: str | None = None) -> str:
    """The same server, user and password, but another database (for example 'scratch')."""
    parts = urlsplit(plain_url(url))
    return urlunsplit((parts.scheme, parts.netloc, "/" + dbname, parts.query, parts.fragment))


def where(url: str) -> str:
    """host:port/database, without the password (safe to print)."""
    p = urlsplit(url)
    return f"{p.hostname}:{p.port or 5432}{p.path}"


def connect(dbname: str | None = None, autocommit: bool = True) -> Any:
    """Open a connection. autocommit=True: every statement is saved at once, unless you write BEGIN yourself."""
    import psycopg

    url = url_for(dbname) if dbname else plain_url()
    try:
        return psycopg.connect(url, autocommit=autocommit, connect_timeout=5)
    except psycopg.OperationalError as e:
        raise SystemExit(HELP.format(where=where(url), error=str(e).strip().splitlines()[0])) from None

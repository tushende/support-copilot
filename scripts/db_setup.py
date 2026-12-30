"""Day 11 Lab 3: create (or reset) the practice database 'scratch' and fill it with the sample data.

    python scripts/db_setup.py                  # create 'scratch' if needed, run schema.sql + seed.sql
    python scripts/db_setup.py --create-user    # Route B only, ONCE: create the copilot user and database
                                                # (asks for the password of the 'postgres' admin user)
    python scripts/db_setup.py --create-user --admin $USER      # Mac (Postgres.app or Homebrew): the admin is your Mac user
    python scripts/db_setup.py --enable-vector  # Day 12, Route B only, ONCE: CREATE EXTENSION vector (needs the admin)

Running it again resets the practice data (schema.sql starts with DROP TABLE).
It never touches the 'copilot' database, which Alembic manages in Lab 4.
"""

import argparse
import getpass
import sys
from pathlib import Path
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from copilot.db.pg import connect, plain_url, where  # noqa: E402

SQL = ROOT / "scripts" / "sql"


def create_user(admin: str) -> None:
    """Route B: a fresh PostgreSQL install only has the admin user 'postgres'. Create our user and database."""
    import psycopg

    p = urlsplit(plain_url())
    user, pw, db = p.username or "copilot", p.password or "copilot", (p.path or "/copilot").lstrip("/")
    admin_pw = getpass.getpass(
        f"Password of the '{admin}' admin user (Windows: the one you chose when installing; Mac: just press Enter): "
    )
    admin_url = f"postgresql://{quote(admin)}:{quote(admin_pw)}@{p.hostname}:{p.port or 5432}/postgres"
    try:
        conn = psycopg.connect(admin_url, autocommit=True, connect_timeout=5)
    except psycopg.OperationalError as e:
        sys.exit(f"Could not log in as {admin} at {p.hostname}:{p.port or 5432}: {str(e).splitlines()[0]}")
    with conn:
        if conn.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (user,)).fetchone():
            print(f"  user {user} already exists")
        else:
            conn.execute(f'CREATE ROLE "{user}" LOGIN CREATEDB PASSWORD {psycopg.sql.quote(pw)}')
            print(f"  created user {user}")
        if conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db,)).fetchone():
            print(f"  database {db} already exists")
        else:
            conn.execute(f'CREATE DATABASE "{db}" OWNER "{user}"')
            print(f"  created database {db}")
    print("Done. Now run:  python scripts/db_setup.py")


def enable_vector(admin: str) -> None:
    """Day 12, Route B: CREATE EXTENSION needs an admin; the copilot user is not one. Run once."""
    import psycopg

    p = urlsplit(plain_url())
    db = (p.path or "/copilot").lstrip("/")
    admin_pw = getpass.getpass(
        f"Password of the '{admin}' admin user (Windows: the one you chose when installing; Mac: just press Enter): "
    )
    admin_url = f"postgresql://{quote(admin)}:{quote(admin_pw)}@{p.hostname}:{p.port or 5432}/{db}"
    try:
        conn = psycopg.connect(admin_url, autocommit=True, connect_timeout=5)
    except psycopg.OperationalError as e:
        sys.exit(f"Could not log in as {admin} at {p.hostname}:{p.port or 5432}: {str(e).splitlines()[0]}")
    with conn:
        if conn.execute("SELECT 1 FROM pg_available_extensions WHERE name = 'vector'").fetchone() is None:
            sys.exit("pgvector is not installed on this server: see the workbook section 'pgvector on Windows'.")
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        v = conn.execute("SELECT extversion FROM pg_extension WHERE extname = 'vector'").fetchone()[0]
        print(f"  vector extension {v} enabled in database {db}")
    print("Done. Now run:  python scripts/check_pgvector.py")


def setup(name: str) -> None:
    conn = connect()  # the main database from DATABASE_URL
    version = conn.execute("SHOW server_version").fetchone()[0].split()[0]
    print(f"Connected to PostgreSQL {version} at {where(plain_url())}")
    if conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", (name,)).fetchone():
        print(f"  database '{name}' exists - resetting its tables")
    else:
        conn.execute(f'CREATE DATABASE "{name}"')  # CREATE DATABASE cannot run inside a transaction: autocommit
        print(f"  created database '{name}'")
    conn.close()

    s = connect(name)
    with s.transaction():  # one transaction: if anything fails, nothing is half-created
        s.execute((SQL / "schema.sql").read_text(encoding="utf-8"))
        s.execute((SQL / "seed.sql").read_text(encoding="utf-8"))
    print("  ran scripts/sql/schema.sql and scripts/sql/seed.sql\n")
    for table in ("customers", "orders", "tickets", "ticket_events"):
        n = s.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table:<14} {n:3d} rows")
    s.close()
    print("\nReady. Try:  python scripts/sql_run.py scripts/sql/practice_queries.sql --pick 1")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--create-user", action="store_true", help="Route B only: create the copilot user and database")
    ap.add_argument("--enable-vector", action="store_true", help="Day 12, Route B only: enable pgvector (admin)")
    ap.add_argument("--admin", default="postgres", help="admin user for --create-user / --enable-vector")
    ap.add_argument("--db", default="scratch", help="name of the practice database (default scratch)")
    a = ap.parse_args()
    if a.create_user:
        create_user(a.admin)
    elif a.enable_vector:
        enable_vector(a.admin)
    else:
        setup(a.db)

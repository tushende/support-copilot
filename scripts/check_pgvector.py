"""Day 12, before Lab 1: is your PostgreSQL ready for the vector table?

Run:  python scripts/check_pgvector.py

VECTOR_BACKEND=array (the default) needs nothing extra: any PostgreSQL 14 or newer works.
VECTOR_BACKEND=pgvector needs the pgvector extension on the server; this script tells you if you have it.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from copilot import config
from copilot.db.pg import connect

try:
    conn = connect()
except Exception as e:  # noqa: BLE001
    print(f"[FIX] cannot reach PostgreSQL ({type(e).__name__}). Start it as on Day 11, check DATABASE_URL in .env.")
    sys.exit(1)
version = conn.execute("SHOW server_version").fetchone()[0].split()[0]
print(f"[OK ] PostgreSQL {version} reachable")
row = conn.execute(
    "SELECT default_version, installed_version FROM pg_available_extensions WHERE name = 'vector'"
).fetchone()
has_pgvector = row is not None
print(f"[ -- ] VECTOR_BACKEND = {config.VECTOR_BACKEND}")

if not config.USE_PGVECTOR:
    print("[OK ] array mode: vectors are stored in a plain real[] column. No extension, no admin step.")
    if has_pgvector:
        print(f"[ -- ] (optional) this server also has pgvector {row[0]}. If you want the HNSW index,")
        print("       put VECTOR_BACKEND=pgvector in .env BEFORE Lab 1 and run this check again.")
    print("\nReady for Lab 1.")
    sys.exit(0)

# VECTOR_BACKEND=pgvector
if not has_pgvector:
    print("[FIX] VECTOR_BACKEND=pgvector, but pgvector is not installed on this server.")
    print(
        "      Simplest fix: delete the VECTOR_BACKEND line from .env (array mode needs nothing). Then run this again."
    )
    sys.exit(1)
default_version, installed = row
print(f"[OK ] pgvector {default_version} is installed on the server")
if installed:
    print(f"[OK ] the vector extension is enabled in this database (version {installed})")
    print("\nReady for Lab 1.")
    sys.exit(0)
is_super = conn.execute("SELECT rolsuper FROM pg_roles WHERE rolname = current_user").fetchone()[0]
if is_super:
    print("[ -- ] not enabled yet: fine, the Lab 1 migration runs CREATE EXTENSION for you")
    print("\nReady for Lab 1.")
    sys.exit(0)
print("[FIX] not enabled yet, and the copilot user may not enable extensions (it is not a superuser)")
print("      Enable it once, as the admin user:")
print("        Windows:  python scripts/db_setup.py --enable-vector")
print("        Mac:      python scripts/db_setup.py --enable-vector --admin $USER")
sys.exit(1)

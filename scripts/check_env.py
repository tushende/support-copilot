"""Environment check. Run:  python scripts/check_env.py"""

import importlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

ok = True


def show(label, good, detail=""):
    global ok
    ok = ok and good
    print(f"[{'OK ' if good else 'FIX'}] {label} {detail}")


show("Python 3.12+", sys.version_info >= (3, 12), sys.version.split()[0])
for pkg in (
    "dotenv",
    "google.genai",
    "numpy",
    "tiktoken",
    "pydantic",
    "pytest",
    "chromadb",
    "httpx",
    "ruff",
    "mypy",
    "pre_commit",
    "typer",
    "sqlalchemy",
    "alembic",
    "psycopg",
    "pgvector",
    "fastapi",
    "uvicorn",
):
    try:
        importlib.import_module(pkg)
        show(f"package {pkg}", True)
    except ImportError:
        show(f"package {pkg}", False, "-> run: pip install -r requirements.txt")

path = shutil.which("git")
show(
    "git",
    bool(path),
    subprocess.run(["git", "--version"], capture_output=True, text=True).stdout.strip() if path else "-> not on PATH",
)
# Day 11: Docker is optional (Route A). psql is optional: scripts/sql_run.py does the same job.
for tool in ("docker", "psql"):
    path = shutil.which(tool)
    out = subprocess.run([tool, "--version"], capture_output=True, text=True).stdout.strip() if path else ""
    print(f"[ -- ] {tool:<7} {out or 'not on PATH (optional)'}")

# Day 7: Spring AI needs Java 21 or newer (Maven is downloaded by spring-copilot/mvnw)
java = shutil.which("java")
if java:
    jv = subprocess.run(["java", "-version"], capture_output=True, text=True)
    txt = (jv.stderr + jv.stdout).strip()
    m = re.search(r'version "(\d+)', txt)
    major = int(m.group(1)) if m else 0
    first = txt.splitlines()[0] if txt else ""
    show("java (21 or newer)", major >= 21, first + ("" if major >= 21 else "  -> install JDK 21 (workbook Lab 0)"))
else:
    show("java (21 or newer)", False, "-> not found: install JDK 21 (workbook Lab 0)")

from copilot import config  # noqa: E402

has_key = bool(config.GEMINI_API_KEY) and not config.GEMINI_API_KEY.startswith("paste-")
show(".env has GEMINI_API_KEY", has_key)

if has_key:
    from copilot.llm import client

    try:
        names = [m.name.replace("models/", "") for m in client().models.list()]
        gen = [n for n in names if n.startswith("gemini") and "embedding" not in n]
        show("API key works", True, f"({len(names)} models visible)")
        for m in (config.GEMINI_MODEL, config.GEMINI_MODEL_2, config.GEMINI_MODEL_3):
            show(
                f"model {m} available",
                m in names,
                "" if m in names else "-> pick another ID from the list below and put it in .env",
            )
        try:
            from copilot.llm import embed

            v = embed(["hello world"])
            show(
                f"embedding model {config.GEMINI_EMBED}",
                v.shape == (1, config.EMBED_DIM),
                f"(vector of {v.shape[1]} numbers)",
            )
        except Exception as e:  # noqa: BLE001
            show(f"embedding model {config.GEMINI_EMBED}", False, f"-> {e}")
        print("\nGemini text models your key can use:")
        for n in sorted(gen):
            print("   ", n)
    except Exception as e:  # noqa: BLE001
        show("API key works", False, f"-> {e}")

# Day 11: is PostgreSQL running? Information only: you start it in Lab 3.
try:
    import psycopg

    from copilot.db.pg import plain_url, where

    with psycopg.connect(plain_url(), connect_timeout=3) as conn:
        v = conn.execute("SHOW server_version").fetchone()
        vec = conn.execute(
            "SELECT default_version, installed_version FROM pg_available_extensions WHERE name = 'vector'"
        ).fetchone()
    print(f"[ -- ] PostgreSQL reachable at {where(plain_url())} (version {v[0].split()[0] if v else '?'})")
    # Day 12: how vectors are stored. Information only: scripts/check_pgvector.py tells you more.
    from copilot import config as _cfg

    if not _cfg.USE_PGVECTOR:
        print("[ -- ] VECTOR_BACKEND=array: vectors in a plain real[] column, nothing to install")
    elif vec is None:
        print("[ -- ] VECTOR_BACKEND=pgvector but pgvector is not on this server -> python scripts/check_pgvector.py")
    else:
        state = "enabled" if vec[1] else "installed, not enabled yet (Lab 1 does it)"
        print(f"[ -- ] VECTOR_BACKEND=pgvector: pgvector {vec[0]} {state}")
except Exception as e:  # noqa: BLE001
    first = str(e).strip().splitlines()[0] if str(e).strip() else type(e).__name__
    print(f"[ -- ] PostgreSQL not reachable yet ({first[:70]}) - fine before Day 11 Lab 3")

print("\nALL GOOD - you are ready for the labs" if ok else "\nFix the [FIX] lines, then run this again.")

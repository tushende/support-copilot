import os
from pathlib import Path

from dotenv import load_dotenv

# Always load the .env that sits in the project root, wherever you run from
ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
GEMINI_MODEL_2 = os.getenv("GEMINI_MODEL_2", "gemini-3.5-flash-lite")
GEMINI_MODEL_3 = os.getenv("GEMINI_MODEL_3", "gemini-3.1-flash-lite")
THINKING_LEVEL = os.getenv("THINKING_LEVEL", "low").strip() or None
GEMINI_EMBED = os.getenv("GEMINI_EMBED_MODEL", "gemini-embedding-001")
EMBED_DIM = int(os.getenv("EMBED_DIM", "768"))
OUTPUTS = ROOT / "outputs"

# Day 11: PostgreSQL. The same address works for Docker (Route A) and a normal install (Route B).
# Format: postgresql+psycopg://USER:PASSWORD@HOST:PORT/DATABASE
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://copilot:copilot@localhost:5432/copilot")

# Day 12: embeddings for the vector table.
# EMBED_OFFLINE=1 uses a small local embedder instead of Gemini: no API calls, no quota, weaker results.
# Use it when your free quota is used up. Never mix the two: run scripts/ingest.py again after switching.
EMBED_OFFLINE = os.getenv("EMBED_OFFLINE", "0").strip().lower() in ("1", "true", "yes")

# VECTOR_BACKEND decides how the vectors are stored. Choose ONCE, before Lab 1.
#   array    (default) a plain PostgreSQL real[] column: works on EVERY PostgreSQL, no extension,
#            no admin step, no download. Exact search only (fine up to tens of thousands of chunks).
#   pgvector the pgvector extension: a vector(768) column and an HNSW index (fast, approximate).
#            Only if your PostgreSQL has pgvector: python scripts/check_pgvector.py tells you.
VECTOR_BACKEND = os.getenv("VECTOR_BACKEND", "array").strip().lower()
if VECTOR_BACKEND not in ("array", "pgvector"):
    raise SystemExit(f"VECTOR_BACKEND must be 'array' or 'pgvector', not {VECTOR_BACKEND!r} (see .env)")
USE_PGVECTOR = VECTOR_BACKEND == "pgvector"

# Day 13: settings of the API
API_TITLE = os.getenv("API_TITLE", "Support Copilot API")
API_MAX_PAGE = int(os.getenv("API_MAX_PAGE", "100"))  # the largest ?limit= a client may ask for
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

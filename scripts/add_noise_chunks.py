"""Day 12 practice, step 2: add thousands of synthetic 'noise' rows so search has real work to do.

    python scripts/add_noise_chunks.py            # array mode: 10,000 rows · pgvector: 20,000 rows
    python scripts/add_noise_chunks.py --n 5000   # fewer, on a slow laptop
    python scripts/add_noise_chunks.py --delete   # remove them again at the end of the practice

With only a few dozen real chunks, PostgreSQL simply reads them all (exact search) and the index
does not matter. Real knowledge bases have hundreds of thousands of chunks. So we add 20,000 rows
that behave like documents about OTHER topics (other departments, other products): 400 groups of
50 similar vectors each. None of them answers our questions, so the right answers are still the
real chunks, but now the index has to find them in a big table. They are marked source = 'noise'.

Bulk-load trick (pgvector only): the script drops the HNSW index, inserts everything, then builds
the index ONCE. Building it once is many times faster than updating it after every single row.
In array mode there is no index, so the rows are simply inserted.
"""

import argparse
import hashlib
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np
from sqlalchemy import delete, func, insert, select, text

from copilot import config
from copilot.config import EMBED_DIM
from copilot.db.base import SessionLocal
from copilot.db.models import KbChunk

INDEX = "ix_kb_chunks_embedding_hnsw"
CREATE_INDEX = (
    f"CREATE INDEX {INDEX} ON kb_chunks USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64)"
)

ap = argparse.ArgumentParser()
ap.add_argument("--n", type=int, default=20000 if config.USE_PGVECTOR else 10000)
ap.add_argument("--delete", action="store_true")
a = ap.parse_args()

with SessionLocal() as s:
    if a.delete:
        n = s.execute(delete(KbChunk).where(KbChunk.source == "noise")).rowcount
        s.commit()
        print(f"Deleted {n} noise rows.")
        sys.exit(0)
    start = s.scalar(select(func.count()).where(KbChunk.source == "noise")) or 0
    rng = np.random.default_rng(start)  # a different seed if you run it twice, so no duplicate hashes
    topics = rng.normal(size=(400, EMBED_DIM))  # 400 'other topics' (random directions)
    t = time.perf_counter()
    if config.USE_PGVECTOR:
        s.execute(text(f"DROP INDEX IF EXISTS {INDEX}"))  # 1. no index while loading
    for first in range(0, a.n, 2000):
        rows = []
        for i in range(first, min(first + 2000, a.n)):
            topic = topics[i % len(topics)] / np.linalg.norm(topics[i % len(topics)])
            v = topic + rng.normal(size=EMBED_DIM) * 0.8 / np.sqrt(EMBED_DIM)  # a document near that topic
            n_id = start + i
            rows.append(
                {
                    "source": "noise",
                    "chunk_index": n_id,
                    "content": f"noise {n_id}",
                    "content_hash": hashlib.sha256(f"noise{n_id}".encode()).hexdigest(),
                    "min_role": "customer",
                    "meta": {"noise": True},
                    "embedding": (v / np.linalg.norm(v)).astype("float32").tolist(),
                }
            )
        s.execute(insert(KbChunk), rows)  # 2. 2,000 rows per statement: much faster than one by one
        print(f"  {first + len(rows):>6} rows added  ({time.perf_counter() - t:.0f}s)")
    if config.USE_PGVECTOR:
        print("  building the HNSW index once ...")
        s.execute(text("SET LOCAL maintenance_work_mem = '256MB'"))  # more memory: a faster index build
        s.execute(text(CREATE_INDEX))  # 3. build the index on all rows at once
    s.commit()  # all of it in one transaction: if anything failed, the table and its index are unchanged
    s.execute(text("ANALYZE kb_chunks"))  # refresh the statistics the planner uses to choose a plan
    s.commit()
    total = s.scalar(select(func.count()).select_from(KbChunk))
print(f"Done in {time.perf_counter() - t:.0f}s: kb_chunks now has {total} rows.")

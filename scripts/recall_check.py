"""Day 12 practice, step 3: how fast is exact search on a big table, and how good is an index?

VECTOR_BACKEND=array (default): there is no index. The script times EXACT search on the real chunks
only and on the whole table with the noise rows, so you see the time grow with the table:
that growth is the reason vector indexes exist.

VECTOR_BACKEND=pgvector:

    python scripts/recall_check.py                 # ef_search 10, 40, 100 and 200 (Gemini embeddings)
    python scripts/recall_check.py --ef 5 10 40 100
    python scripts/recall_check.py --offline

For the 20 test questions it gets the top 5 twice:
    exact   the index switched off: PostgreSQL compares the question with EVERY row (perfect, slow)
    HNSW    the index on: a graph search that looks at only part of the table (fast, approximate)
recall@5 = how many of the exact top 5 the index also found (1.00 = all of them).
hnsw.ef_search = how many candidates the graph search keeps while it walks (higher = better recall, slower).
Run add_noise_chunks.py first, otherwise the table is too small to use the index at all.
"""

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sqlalchemy import func, select, text

from copilot import config
from copilot.db.base import SessionLocal
from copilot.db.models import KbChunk
from copilot.db.vector import distance_expr
from copilot.embedder import embed_texts

ap = argparse.ArgumentParser()
ap.add_argument("--ef", type=int, nargs="+", default=[10, 40, 100, 200], help="hnsw.ef_search values to try")
ap.add_argument("--offline", action="store_true")
a = ap.parse_args()

questions = [t["q"] for t in json.loads((ROOT / "data" / "retrieval_tests.json").read_text(encoding="utf-8"))][:20]
vectors = embed_texts(questions, task_type="RETRIEVAL_QUERY", offline=True if a.offline else None)


def write(md):
    config.OUTPUTS.mkdir(exist_ok=True)
    (config.OUTPUTS / "recall_check.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("Written: outputs/recall_check.md")


if not config.USE_PGVECTOR:
    with SessionLocal() as s:
        rows = s.scalar(select(func.count()).select_from(KbChunk))
        noise = s.scalar(select(func.count()).where(KbChunk.source == "noise"))
        real = rows - noise
        print(f"kb_chunks: {rows} rows ({noise} noise)   VECTOR_BACKEND=array: exact search, no index")
        if not noise:
            print("  (no noise rows yet: run python scripts/add_noise_chunks.py first)")

        def timed(only_real: bool) -> float:
            times = []
            for qv in vectors:
                stmt = select(KbChunk.id).order_by(distance_expr(qv)).limit(5)
                if only_real:
                    stmt = stmt.where(KbChunk.source != "noise")
                t = time.perf_counter()
                list(s.scalars(stmt))
                times.append((time.perf_counter() - t) * 1000)
            return sum(times) / len(times)

        results = [(f"exact, {real} real chunks only", timed(True)), (f"exact, all {rows} rows", timed(False))]
    print(f"\n  {'search':<34} {'ms/query':>9}")
    for name, ms in results:
        print(f"  {name:<34} {ms:9.1f}")
    per_row = results[1][1] / max(rows, 1)
    print(f"\n  about {per_row * 1000:.0f} microseconds per row: 10x the rows = about 10x the time.")
    print("  An index (pgvector HNSW) answers the same query in a few ms by NOT reading every row.")
    write(
        [
            "# Exact search timing (VECTOR_BACKEND=array)",
            "",
            f"kb_chunks rows: {rows} ({noise} noise)",
            "",
            "| Search | ms per query |",
            "|---|---|",
            *[f"| {n} | {m:.1f} |" for n, m in results],
        ]
    )
    sys.exit(0)


def top5(s, qv):
    dist = KbChunk.embedding.cosine_distance(qv)
    t = time.perf_counter()
    ids = list(s.scalars(select(KbChunk.id).order_by(dist).limit(5)))
    return ids, (time.perf_counter() - t) * 1000


with SessionLocal() as s:
    rows = s.scalar(select(func.count()).select_from(KbChunk))
    noise = s.scalar(select(func.count()).where(KbChunk.source == "noise"))
    print(f"kb_chunks: {rows} rows ({noise} noise)")
    plan = "\n".join(
        r[0]
        for r in s.execute(
            text("EXPLAIN SELECT id FROM kb_chunks ORDER BY embedding <=> CAST(:v AS vector) LIMIT 5"),
            {"v": str(vectors[0])},
        )
    )
    uses_index = "ix_kb_chunks_embedding_hnsw" in plan
    print(f"The planner {'USES' if uses_index else 'does NOT use'} the HNSW index for this query.")
    if not uses_index:
        print("  (table too small: run python scripts/add_noise_chunks.py first)")

    exact, exact_ms = [], []
    for qv in vectors:
        s.execute(text("SET LOCAL enable_indexscan = off"))  # this transaction only: no index
        ids, ms = top5(s, qv)
        s.rollback()
        exact.append(set(ids))
        exact_ms.append(ms)
    results = [("exact (no index)", 1.0, sum(exact_ms) / len(exact_ms))]
    for ef in a.ef:
        overlap, times = [], []
        for qv, truth in zip(vectors, exact):
            s.execute(text(f"SET LOCAL hnsw.ef_search = {int(ef)}"))
            ids, ms = top5(s, qv)
            s.rollback()
            overlap.append(len(set(ids) & truth) / 5)
            times.append(ms)
        results.append((f"HNSW ef_search={ef}", sum(overlap) / len(overlap), sum(times) / len(times)))

print(f"\n  {'search':<22} {'recall@5':>9} {'ms/query':>9}")
for name, recall, ms in results:
    print(f"  {name:<22} {recall:9.2f} {ms:9.1f}")
md = [
    "# Recall check",
    "",
    f"kb_chunks rows: {rows} ({noise} noise)",
    "",
    "| Search | recall@5 | ms per query |",
    "|---|---|---|",
    *[f"| {n} | {r:.2f} | {m:.1f} |" for n, r, m in results],
]
write(md)

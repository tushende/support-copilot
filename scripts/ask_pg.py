"""Day 12 Lab 1: ask the knowledge base in PostgreSQL. Prints the nearest chunks.

python scripts/ask_pg.py "How long do refunds take?"
python scripts/ask_pg.py "first response time for high priority" --role agent
python scripts/ask_pg.py "refund" --source refund_policy.md --k 2
python scripts/ask_pg.py "How long do refunds take?" --sql      # also show the SQL that ran
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from copilot.db.base import SessionLocal, engine
from copilot.db.vector import similar, vector_ready

ap = argparse.ArgumentParser()
ap.add_argument("question")
ap.add_argument("--k", type=int, default=3, help="how many chunks (default 3)")
ap.add_argument("--source", help="only this document, e.g. refund_policy.md")
ap.add_argument("--role", default="customer", choices=["customer", "agent"], help="who is asking (default customer)")
ap.add_argument("--exact", action="store_true", help="no index: compare with every row")
ap.add_argument("--offline", action="store_true", help="local embedder (use it if you ingested with --offline)")
ap.add_argument("--sql", action="store_true", help="print the SQL statements")
a = ap.parse_args()

engine.echo = a.sql  # SQLAlchemy prints every statement it sends
with SessionLocal() as s:
    ok, why = vector_ready(s)
    if not ok:
        sys.exit(f"Not ready: {why}")
    rows = similar(
        s, a.question, k=a.k, source=a.source, role=a.role, exact=a.exact, offline=True if a.offline else None
    )
print(f"\nQuestion: {a.question}   (role={a.role}{', source=' + a.source if a.source else ''}, k={a.k})")
if not rows:
    print("  no chunks found (is the table empty? run python scripts/ingest.py)")
for chunk, d in rows:
    print(f"  {d:.3f}  {chunk.source:<22} #{chunk.chunk_index}  {chunk.content[:70].replace(chr(10), ' ')}")

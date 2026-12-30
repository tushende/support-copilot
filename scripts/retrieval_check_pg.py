"""Day 12 practice, step 1: how often is the right document in the top k? (hit rate at k = 1, 3, 5)

    python scripts/retrieval_check_pg.py            (Gemini embeddings)
    python scripts/retrieval_check_pg.py --offline  (if you ingested with --offline)

Reads the 20 questions in data/retrieval_tests.json ({"q": ..., "expected": "file.md"}).
It asks as role 'agent', so internal documents (sla.md, escalation.md) can be found too.
Writes outputs/retrieval_hits.md: paste its table into docs/retrieval_report.md.
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from copilot import config
from copilot.db.base import SessionLocal
from copilot.db.vector import similar_to_vector, vector_ready
from copilot.embedder import embed_texts, embedder_name

ap = argparse.ArgumentParser()
ap.add_argument("--offline", action="store_true")
a = ap.parse_args()
offline = True if a.offline else None

tests = json.loads((ROOT / "data" / "retrieval_tests.json").read_text(encoding="utf-8"))
vectors = embed_texts([t["q"] for t in tests], task_type="RETRIEVAL_QUERY", offline=offline)  # one batch call
hits = {1: 0, 3: 0, 5: 0}
lines = []
with SessionLocal() as s:
    ok, why = vector_ready(s)
    if not ok:
        sys.exit(f"Not ready: {why}")
    for t, qv in zip(tests, vectors):
        rows = similar_to_vector(s, qv, k=5, role="agent")
        sources = [c.source for c, _ in rows if c.source != "noise"]
        rank = sources.index(t["expected"]) + 1 if t["expected"] in sources else None
        for k in hits:
            hits[k] += 1 if rank is not None and rank <= k else 0
        mark = f"rank {rank}" if rank else "MISS"
        lines.append(f"| {t['q'][:60]} | {t['expected']} | {mark} | {sources[0] if sources else '-'} |")
        print(f"  {mark:<7} {t['expected']:<22} {t['q'][:60]}")

n = len(tests)
summary = "  ".join(f"hit@{k} {hits[k]}/{n} ({100 * hits[k] / n:.0f}%)" for k in hits)
print(f"\n{summary}   embedder {embedder_name(offline)}")
md = [
    f"# Retrieval hits ({embedder_name(offline)})",
    "",
    "| k | hits | hit rate |",
    "|---|---|---|",
    *[f"| {k} | {hits[k]}/{n} | {100 * hits[k] / n:.0f}% |" for k in hits],
    "",
    "| Question | Expected | Result | Top source |",
    "|---|---|---|---|",
    *lines,
]
config.OUTPUTS.mkdir(exist_ok=True)
(config.OUTPUTS / "retrieval_hits.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("Written: outputs/retrieval_hits.md")

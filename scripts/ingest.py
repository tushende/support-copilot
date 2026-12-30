"""Day 12 Lab 2: load the knowledge base into PostgreSQL (kb_chunks). Safe to run again and again.

python scripts/ingest.py              # Gemini embeddings (the default)
python scripts/ingest.py --offline    # local embedder: no API calls, no quota (weaker search)
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from copilot.ingest import KB_DIR, ingest_dir

ap = argparse.ArgumentParser()
ap.add_argument("--offline", action="store_true", help="use the local embedder instead of Gemini")
ap.add_argument("--kb", default=str(KB_DIR), help="folder with the .md documents (default data/kb)")
a = ap.parse_args()

r = ingest_dir(Path(a.kb), offline=True if a.offline else None)
print(f"Embedder: {r['embedder']}")
print(f"{r['files']} files -> {r['chunks']} chunks")
print(f"  added     {r['added']:3}   (new or changed text: embedded now)")
print(f"  deleted   {r['deleted']:3}   (text that no longer exists)")
print(f"  unchanged {r['unchanged']:3}   (same text, same embedder: skipped)")
print(f"Embedding calls made: {r['embedded']} chunks")

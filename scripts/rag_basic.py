"""Lab 1 (Day 6): basic RAG, end to end, answering with sources.

Run:
    python scripts/rag_basic.py "How long does a refund for a duplicate charge take?"
    python scripts/rag_basic.py "..." --k 5        # use 5 chunks instead of 3
    python scripts/rag_basic.py                    # ask several questions; empty line = finish

Needs the Chroma index from Day 5:  python scripts/build_index.py
Writes: outputs/rag_answers.md (every question, answer and sources)
"""

import argparse
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from copilot.rag import answer, cited_files  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("question", nargs="*")
ap.add_argument("--k", type=int, default=3)
args = ap.parse_args()
LOG = ROOT / "outputs" / "rag_answers.md"


def run(q):
    ans, hits = answer(q, args.k)
    print("\n" + "=" * 78 + f"\nQUESTION: {q}\n" + "-" * 78)
    print("1. RETRIEVE: the chunks found by meaning")
    for i, h in enumerate(hits, 1):
        print(
            f"   [{i}] {h['score']:.3f}  {h['source']} (chunk {h['chunk']})  {h['text'][:90].replace(chr(10), ' ')}..."
        )
    print("2. AUGMENT: those chunks + the question go into one prompt (with guardrails)")
    print("3. GENERATE:")
    print("\n   " + ans.answer.replace("\n", "\n   "))
    files = cited_files(ans, hits)
    cited = ", ".join("[" + str(n) + "] " + str(name) for n, name in zip(ans.sources, files)) or "none"
    print(f"\n   found={ans.found}   sources cited: {cited}")
    LOG.parent.mkdir(exist_ok=True)
    new = not LOG.exists()
    with LOG.open("a", encoding="utf-8") as f:
        if new:
            f.write("# RAG answers\n\n| Date and time | Question | Answer | Found | Sources |\n|---|---|---|---|---|\n")
        answer_one_line = str(ans.answer).replace("|", "/").replace("\n", " ")
        files_text = ", ".join(str(x) for x in files) or "-"
        f.write(f"| {datetime.now():%Y-%m-%d %H:%M} | {q} | {answer_one_line} | {ans.found} | {files_text} |\n")


if args.question:
    run(" ".join(args.question))
else:
    print("Type a question and press Enter. Empty line = finish.")
    while q := input("\nQuestion > ").strip():
        run(q)
print("\nSaved to outputs/rag_answers.md")

"""Practice (Day 6): evaluate the RAG pipeline on 15 questions, 3 of which cannot be answered.

Run:    python scripts/eval_rag.py            (k = 3 chunks)
        python scripts/eval_rag.py --k 5
        python scripts/eval_rag.py --auto     (no marking: only the automatic checks)

For each answerable question you mark the answer:
    c = correct      right, and supported by the cited sources
    g = grounded     uses the sources but is incomplete or partly wrong
    h = hallucinated says things that are NOT in the sources
Unanswerable questions are marked automatically: "I don't know" = correct, anything else = hallucinated.
Also checked automatically: did retrieval bring the expected file into the top k?

Writes: rag_eval_sheet.md (one section per run, with chunk size and k, so you can compare settings)
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from copilot.rag import answer, cited_files  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--k", type=int, default=3)
ap.add_argument("--auto", action="store_true")
args = ap.parse_args()

qs = json.loads((ROOT / "data" / "rag_questions.json").read_text(encoding="utf-8"))
info = ROOT / "vectordb" / "index_info.json"
chunk = json.loads(info.read_text())["chunk_size"] if info.exists() else 600


def mark(prompt):
    while (a := input(prompt).strip().lower()) not in ("c", "g", "h"):
        print("   type c, g or h")
    return a


rows, score = [], {"c": 0, "g": 0, "h": 0, "-": 0}
hit = 0
print(f"Evaluating {len(qs)} questions with chunk size {chunk} and k={args.k}...\n")
for i, t in enumerate(qs, 1):
    ans, hits = answer(t["q"], args.k)
    files = [h["source"] for h in hits]
    retrieved = "n/a" if t["expected_source"] is None else ("yes" if t["expected_source"] in files else "NO")
    hit += retrieved == "yes"
    print("=" * 78 + f"\n{i:>2}. {t['q']}\n    expected: {t['key_fact']}")
    print(f"    retrieved: {', '.join(files)}   (expected file in top {args.k}: {retrieved})")
    print("    ANSWER: " + ans.answer.replace("\n", " "))
    print(f"    found={ans.found}  cited: {', '.join(cited_files(ans, hits)) or 'none'}")
    if t["expected_source"] is None:
        m = "c" if not ans.found else "h"
        print(
            f"    unanswerable -> marked automatically: {'correct (said I do not know)' if m == 'c' else 'HALLUCINATED'}"
        )
    elif args.auto:
        m = "-"
    else:
        m = mark("    Mark it: c = correct, g = grounded but incomplete, h = hallucinated  > ")
    score[m] += 1
    label = {"c": "correct", "g": "grounded", "h": "HALLUCINATED", "-": "not marked"}[m]
    rows.append(
        f"| {i} | {t['q']} | {ans.answer.replace('|', '/').replace(chr(10), ' ')} | {', '.join(cited_files(ans, hits)) or '-'} | {retrieved} | {label} |"
    )

answerable = sum(1 for t in qs if t["expected_source"])
summary = (
    f"chunk size {chunk}, k={args.k}: correct {score['c']}/{len(qs)}, grounded {score['g']}, "
    f"hallucinated {score['h']}, retrieval hit {hit}/{answerable}"
)
sheet = ROOT / "rag_eval_sheet.md"
new = not sheet.exists()
with sheet.open("a", encoding="utf-8") as f:
    if new:
        f.write(
            "# RAG evaluation sheet v0\n\nOne section per run. Change ONE setting at a time (chunk size or k) and compare.\n"
        )
    f.write(
        f"\n## Run {datetime.now():%Y-%m-%d %H:%M}: {summary}\n\n"
        "| # | Question | Answer | Cited | Right file retrieved | Mark |\n|---|---|---|---|---|---|\n"
        + "\n".join(rows)
        + "\n\nWhat I changed and what happened (write 1 line): \n"
    )
print("\n" + summary + "\nAdded a section to rag_eval_sheet.md")

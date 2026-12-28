"""Lab 1 (Day 8): a tool-calling agent in Python with Gemini function calling.

Run:
    python scripts/agent_tools.py "Where is my order ORD-1002?"
    python scripts/agent_tools.py                      # several questions; empty line = finish
    python scripts/agent_tools.py "..." --max-steps 2  # see the safety stop

Writes: outputs/agent_trace.md (every question, each step, tools, results, answer)
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from copilot.agent import run_agent, tools_used  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("question", nargs="*")
ap.add_argument("--max-steps", type=int, default=5)
args = ap.parse_args()
LOG = ROOT / "outputs" / "agent_trace.md"


def run(q: str) -> None:
    print("\n" + "=" * 78 + f"\nQUESTION: {q}\n" + "-" * 78)
    answer, steps = run_agent(q, max_steps=args.max_steps)
    used = tools_used(steps)
    print("-" * 78 + f"\nANSWER: {answer}\n\n   tools used: {', '.join(used) or 'none'}   steps: {len(steps)}")
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"\n## {datetime.now():%Y-%m-%d %H:%M}  {q}\n\n")
        for s in steps:
            for c in s.tool_calls:
                f.write(
                    f"- step {s.number}: `{c['tool']}({json.dumps(c['args'])})` -> `{json.dumps(c['result'], ensure_ascii=False)[:300]}`\n"
                )
            if s.text:
                f.write(f"- step {s.number}: final answer\n")
        f.write(f"\n**Answer:** {answer}\n\n**Tools used:** {', '.join(used) or 'none'}\n")


if args.question:
    run(" ".join(args.question))
else:
    print(
        "Type a question and press Enter. Empty line = finish. Try order ids ORD-1001 to ORD-1008 and tickets TKT-501 to TKT-505."
    )
    while q := input("\nQuestion > ").strip():
        run(q)
print("\nSaved to outputs/agent_trace.md")

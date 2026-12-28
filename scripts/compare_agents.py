"""Lab 2 (Day 8): the same questions to the Python agent and the Spring AI agent; compare tools and answers.

Start the Spring app first (terminal 1):
    Windows: powershell -ExecutionPolicy Bypass -File spring-copilot\\run_spring.ps1
    Mac:     bash spring-copilot/run_spring.sh
Then (terminal 2):
    python scripts/compare_agents.py

Uses httpx (new today) to call http://localhost:8080/agent.
Writes: outputs/agent_python_vs_spring.md
"""

import json
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import httpx  # noqa: E402

from copilot.agent import run_agent, tools_used  # noqa: E402

SPRING = "http://localhost:8080"
JAVA_NAMES = {
    "getOrderStatus": "get_order_status",
    "getTicketStatus": "get_ticket_status",
    "searchHelpCentre": "search_help_centre",
}

try:
    httpx.get(f"{SPRING}/agent", timeout=5)
except httpx.HTTPError:
    sys.exit("The Spring app is not running on http://localhost:8080. Start it first (see the top of this file).")

qs = json.loads((ROOT / "data" / "agent_questions.json").read_text(encoding="utf-8"))
rows, score = [], {"py": 0, "sp": 0}
for i, t in enumerate(qs, 1):
    t0 = time.time()
    py_answer, steps = run_agent(t["q"], verbose=False)
    py_tools = tools_used(steps)
    py_s = time.time() - t0
    t0 = time.time()
    r = httpx.get(f"{SPRING}/agent", params={"question": t["q"]}, timeout=120).json()
    sp_s = time.time() - t0
    sp_tools = [JAVA_NAMES.get(c.split("(")[0], c) for c in r["toolCalls"]]
    exp = set(t["expected_tools"])
    py_ok, sp_ok = set(py_tools) == exp, set(sp_tools) == exp
    score["py"] += py_ok
    score["sp"] += sp_ok
    print("=" * 78 + f"\n{i}. {t['q']}\n   expected tools: {', '.join(exp) or 'none'}")
    print(
        f"   PYTHON ({py_s:.1f}s) tools: {', '.join(py_tools) or 'none'}  {'ok' if py_ok else 'DIFFERENT'}\n   {py_answer}"
    )
    print(
        f"   SPRING ({sp_s:.1f}s) tools: {', '.join(sp_tools) or 'none'}  {'ok' if sp_ok else 'DIFFERENT'}\n   {r['answer']}"
    )
    rows.append(
        f"| {i} | {t['q']} | {', '.join(exp) or 'none'} | {', '.join(py_tools) or 'none'} | {', '.join(sp_tools) or 'none'} | "
        f"{py_answer.replace('|', '/').replace(chr(10), ' ')[:140]} | {str(r['answer']).replace('|', '/').replace(chr(10), ' ')[:140]} |"
    )

n = len(qs)
summary = f"Expected tools used: Python {score['py']}/{n}, Spring AI {score['sp']}/{n}."
out = ROOT / "outputs" / "agent_python_vs_spring.md"
out.parent.mkdir(exist_ok=True)
out.write_text(
    "\n".join(
        [
            f"# Tool calling: Python vs Spring AI ({datetime.now():%Y-%m-%d %H:%M})",
            "",
            summary,
            "",
            "| # | Question | Expected tools | Python tools | Spring tools | Python answer | Spring answer |",
            "|---|---|---|---|---|---|---|",
            *rows,
            "",
            "## What I noticed (3 lines)",
            "",
            "- ",
            "- ",
            "- ",
            "",
        ]
    ),
    encoding="utf-8",
)
print("\n" + summary + "\nSaved outputs/agent_python_vs_spring.md")

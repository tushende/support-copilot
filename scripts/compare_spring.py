"""Practice (Day 7): run the same library prompts in Python and in Spring AI, and compare.

Start the Spring app first (in a second terminal):
    Windows: powershell -ExecutionPolicy Bypass -File spring-copilot\\run_spring.ps1
    Mac:     bash spring-copilot/run_spring.sh
Then:
    python scripts/compare_spring.py                       # triage_v1 and faq_answer_v1
    python scripts/compare_spring.py extract_v1 reply_v1   # any prompts you choose

For every test input in the prompt file, it calls Gemini from Python and from Spring
(GET http://localhost:8080/library/<name>?input=...), shows both answers, and asks which is better.
Writes: outputs/spring_vs_python.md
"""

import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from copilot.llm import chat  # noqa: E402

SPRING = "http://localhost:8080"
names = sys.argv[1:] or ["triage_v1", "faq_answer_v1"]


def spring(name, text):
    url = f"{SPRING}/library/{name}?" + urllib.parse.urlencode({"input": text})
    t = time.time()
    with urllib.request.urlopen(url, timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))["output"], time.time() - t


def ask(q):
    while (a := input(q).strip().lower()) not in ("p", "s", "e"):
        print("   type p, s or e")
    return a


try:
    urllib.request.urlopen(f"{SPRING}/library/none?input=x", timeout=5)
except urllib.error.HTTPError:
    pass  # 404 means the app is running
except Exception:
    sys.exit("The Spring app is not running on http://localhost:8080. Start it first (see the top of this file).")

rows, wins = [], {"p": 0, "s": 0, "e": 0}
for name in names:
    text = (ROOT / "prompts" / "library" / f"{name}.md").read_text(encoding="utf-8")
    ptext = re.search(r"^## Prompt text\s*\n(.+?)(?=^## |\Z)", text, re.S | re.M).group(1).strip()
    tests = re.findall(r"^## Test \d+\s*\nInput:\s*(.+?)\s*\nExpected:\s*(.+?)\s*$", text, re.M)
    for i, (inp, exp) in enumerate(tests, 1):
        t = time.time()
        py = chat(ptext.replace("{input}", inp), temperature=0.3).text.strip()
        py_s = time.time() - t
        sp, sp_s = spring(name, inp)
        sp = sp.strip()
        print("=" * 78 + f"\n{name} | test {i}\nINPUT:    {inp}\nEXPECTED: {exp}\n" + "-" * 78)
        print(f"PYTHON ({py_s:.1f}s):\n{py}\n" + "-" * 78 + f"\nSPRING AI ({sp_s:.1f}s):\n{sp}\n" + "-" * 78)
        w = ask("   Better?  p = Python, s = Spring, e = equal  > ")
        wins[w] += 1
        rows.append(
            f"| {name} | {inp} | {py.replace('|', '/').replace(chr(10), ' ')[:160]} | {sp.replace('|', '/').replace(chr(10), ' ')[:160]} | "
            f"{ {'p': 'Python', 's': 'Spring', 'e': 'equal'}[w] } | {py_s:.1f}s / {sp_s:.1f}s |"
        )

out = ROOT / "outputs" / "spring_vs_python.md"
out.parent.mkdir(exist_ok=True)
out.write_text(
    "\n".join(
        [
            f"# Comparison note: Python vs Spring AI ({datetime.now():%Y-%m-%d %H:%M})",
            "",
            f"Same prompt files, same Gemini model. Python better {wins['p']}, Spring better {wins['s']}, equal {wins['e']}.",
            "",
            "| Prompt | Input | Python answer | Spring AI answer | Better | Time (Python / Spring) |",
            "|---|---|---|---|---|---|",
            *rows,
            "",
            "## What I noticed (write 3 lines: quality, speed, developer effort)",
            "",
            "- ",
            "- ",
            "- ",
            "",
        ]
    ),
    encoding="utf-8",
)
print(f"\nPython better {wins['p']}, Spring better {wins['s']}, equal {wins['e']}. Saved outputs/spring_vs_python.md")

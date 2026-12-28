"""Day 8 practice: check that docs/agent_spec_v0.md is complete.

Run:    python scripts/spec_check.py
A section is complete when it has at least one line that is not the example (lines starting with >).
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
text = (ROOT / "docs" / "agent_spec_v0.md").read_text(encoding="utf-8")
sections = re.split(r"^## ", text, flags=re.M)[1:]
missing = 0
for s in sections:
    title, _, body = s.partition("\n")
    own = []
    for ln in body.splitlines():
        t = ln.strip()
        if not t or "> " in t or t.startswith(">"):  # empty, or still the example
            continue
        if set(t) <= set("|-: ") or t.startswith(("| Tool |", "| Risk |")):  # table header or separator
            continue
        own.append(t)
    ok = bool(own)
    missing += not ok
    print(f"[{'OK ' if ok else 'TODO'}] {title.strip()}")
print(
    f"\n{len(sections) - missing}/{len(sections)} sections written in your own words."
    + (
        "  Agent spec v0 is complete."
        if not missing
        else "  Replace the example lines (starting with >) with your own."
    )
)
sys.exit(1 if missing else 0)

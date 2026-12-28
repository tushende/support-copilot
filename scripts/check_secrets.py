"""Day 9: a pre-commit hook that stops a commit containing a .env file or an API key.

pre-commit passes the names of the files being committed. Exit code 1 = block the commit.
Test it by hand:   python scripts/check_secrets.py .env.example
"""

import re
import sys
from pathlib import Path

PATTERNS = {
    "Google API key": re.compile(r"AIza[0-9A-Za-z_\-]{35}"),
    "OpenAI API key": re.compile(r"sk-[A-Za-z0-9_\-]{20,}"),
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
}

problems = []
for name in sys.argv[1:]:
    p = Path(name)
    if p.name == ".env" or (p.name.startswith(".env.") and p.name != ".env.example"):
        problems.append(f"{name}: .env files must never be committed")
        continue
    try:
        text = p.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        continue
    for label, rx in PATTERNS.items():
        if rx.search(text):
            problems.append(f"{name}: looks like a {label}")

if problems:
    print("COMMIT BLOCKED - secrets found:")
    for line in problems:
        print("  " + line)
    print("Remove the secret (keep keys only in .env, which is in .gitignore), then commit again.")
    sys.exit(1)

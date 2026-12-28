"""Day 10 practice: start the llm_cli tool (the code is in src/copilot/cli.py).

python scripts/llm_cli.py data/batch_tickets.txt
python scripts/llm_cli.py data/batch_tickets.txt --limit 3
python scripts/llm_cli.py data/batch_tickets.txt --dry-run
python scripts/llm_cli.py --help
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from copilot.cli import app  # noqa: E402

app()

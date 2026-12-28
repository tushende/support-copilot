"""Drill 5 (Day 9)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_json_file(path: str | Path) -> list[dict[str, Any]]:
    """Load a JSON file that holds a list.
    - File missing: return an empty list [].
    - File is not valid JSON: raise ValueError with a message that contains the file name.

    Hint: try / except FileNotFoundError and json.JSONDecodeError; "raise ValueError(...) from e".
    """
    raise NotImplementedError("Write your solution here")

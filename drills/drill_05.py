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
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError as e:
        raise ValueError(f"{Path(path).name} is not valid JSON: {e}") from e

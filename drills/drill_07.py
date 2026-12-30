"""Drill 7 (Day 9)."""

from __future__ import annotations

import json
from typing import Any


def extract_json(text: str) -> dict[str, Any]:
    """Get the JSON object out of an LLM reply, which may have text around it or ``` fences.

    Examples: extract_json('Sure! ```json\n{"a": 1}\n```') -> {"a": 1}
              extract_json('{"a": 1}') -> {"a": 1}
    If there is no valid JSON object, raise ValueError("no JSON object found").
    Hint: find the first "{" and the last "}" with str.find and str.rfind, then json.loads.
    """
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        try:
            return json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            pass
    raise ValueError("no JSON object found")

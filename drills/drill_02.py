"""Drill 2 (Day 9)."""

from __future__ import annotations


def safe_float(value: object, default: float = 0.0) -> float:
    """Turn a value into a float. Remove commas ("1,250" -> 1250.0). Return default if it cannot be converted.

    Examples: safe_float("1499") -> 1499.0 ; safe_float("1,250") -> 1250.0 ; safe_float("") -> 0.0 ;
              safe_float(None, -1.0) -> -1.0 ; safe_float("abc") -> 0.0
    Hint: try / except (ValueError, TypeError).
    """
    try:
        return float(str(value).replace(",", ""))
    except ValueError:
        return default

"""Drill 6 (Day 9)."""

from __future__ import annotations

from typing import Any


def open_high_priority(tickets: list[dict[str, Any]]) -> list[str]:
    """Return the ids of tickets that are high priority AND not resolved, sorted.

    Example with data/drills/tickets.json -> ["TKT-602", "TKT-604"]
    Hint: one list comprehension, then sorted().
    """
    return sorted(t["ticket_id"] for t in tickets if t["priority"] == "high" and t["status"] != "resolved")

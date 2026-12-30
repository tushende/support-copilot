"""Drill 3 (Day 9)."""

from __future__ import annotations

from drills.drill_02 import safe_float


def total_amount(rows: list[dict[str, str]]) -> float:
    """Add up the "amount_inr" column. Empty or bad values count as 0. Use safe_float from drill 2.

    Example: total_amount(read_csv_rows("data/drills/sales.csv")) -> 6497.0
    Hint: sum(...) over a generator expression.
    """
    return sum(safe_float(row.get("amount_inr")) for row in rows)

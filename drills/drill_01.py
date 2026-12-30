"""Drill 1 (Day 9)."""

from __future__ import annotations

import csv
from pathlib import Path


def read_csv_rows(path: str | Path) -> list[dict[str, str]]:
    """Read a CSV file with a header row and return one dict per row.

    Example: read_csv_rows("data/drills/sales.csv")[0]
             -> {"order_id": "ORD-3001", "city": "Mumbai", "channel": "app", "amount_inr": "1499"}
    Hint: csv.DictReader, and open the file with newline="" and encoding="utf-8".
    """
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

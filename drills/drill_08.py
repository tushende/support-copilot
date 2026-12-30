"""Drill 8 (Day 9)."""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from copilot.models import Order


def validate_orders(rows: list[dict[str, Any]]) -> tuple[list[Order], list[str]]:
    """Validate each row with the Order model. Return (valid orders, error messages).
    One message per bad row, in the form "row 2: order_id: String should match pattern '^ORD-\\d{4}$'"
    (row numbers start at 1; use the FIRST error of each bad row).

    Example: validate_orders(load_json_file("data/bad_orders.json")) -> 1 valid order and 5 messages
    Hint: try / except ValidationError; e.errors()[0] has "loc" and "msg".
    """
    good: list[Order] = []
    errors: list[str] = []
    for number, row in enumerate(rows, start=1):
        try:
            good.append(Order.model_validate(row))
        except ValidationError as e:
            first = e.errors()[0]
            field = ".".join(str(part) for part in first["loc"])
            errors.append(f"row {number}: {field}: {first['msg']}")
    return good, errors

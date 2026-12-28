"""Day 8: the tools our agent may use, and the registry that runs them.

A tool is an ordinary Python function plus a description the model can read.
The model never runs code itself: it ASKS for a tool by name with arguments; OUR code runs it
and sends the result back. That is function calling.

Data comes from data/orders.csv and data/tickets.csv (in memory, no database yet: that is Day 11).
"""

from __future__ import annotations

import csv
from collections.abc import Callable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str, key: str) -> dict[str, dict[str, str]]:
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as f:
        return {row[key]: row for row in csv.DictReader(f)}


ORDERS = _load("orders.csv", "order_id")
TICKETS = _load("tickets.csv", "ticket_id")


def get_order_status(order_id: str) -> dict[str, Any]:
    """Look up one order by its id, e.g. ORD-1002."""
    row = ORDERS.get(order_id.strip().upper())
    if row is None:
        return {"found": False, "order_id": order_id, "message": "No order with this id."}
    return {"found": True, **row, "amount_inr": float(row["amount_inr"])}


def get_ticket_status(ticket_id: str) -> dict[str, Any]:
    """Look up one support ticket by its id, e.g. TKT-501."""
    row = TICKETS.get(ticket_id.strip().upper())
    if row is None:
        return {"found": False, "ticket_id": ticket_id, "message": "No ticket with this id."}
    return {"found": True, **row}


def search_help_centre(query: str) -> dict[str, Any]:
    """Search the help-centre documents (Day 5 index) and return the 2 best chunks with their source."""
    from .rag import retrieve

    hits = retrieve(query, k=2)
    return {"results": [{"source": h["source"], "text": h["text"][:700]} for h in hits]}


# What the MODEL sees: name, description and a JSON schema of the arguments.
DECLARATIONS: list[dict[str, Any]] = [
    {
        "name": "get_order_status",
        "description": "Get the live status, item, amount, courier and expected delivery date of one customer order.",
        "parameters": {
            "type": "object",
            "properties": {"order_id": {"type": "string", "description": "Order id, format ORD-1234"}},
            "required": ["order_id"],
        },
    },
    {
        "name": "get_ticket_status",
        "description": "Get the status, priority and latest update of one support ticket.",
        "parameters": {
            "type": "object",
            "properties": {"ticket_id": {"type": "string", "description": "Ticket id, format TKT-123"}},
            "required": ["ticket_id"],
        },
    },
    {
        "name": "search_help_centre",
        "description": "Search the help-centre policies (refunds, returns, delivery, payments, accounts). Use for policy questions.",
        "parameters": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "A short search query"}},
            "required": ["query"],
        },
    },
]

# What OUR code runs: tool name -> Python function. Only these names can ever run.
REGISTRY: dict[str, Callable[..., dict[str, Any]]] = {
    "get_order_status": get_order_status,
    "get_ticket_status": get_ticket_status,
    "search_help_centre": search_help_centre,
}


def run_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    """Run a tool safely: unknown names and errors become a result the model can read, never a crash."""
    fn = REGISTRY.get(name)
    if fn is None:
        return {"error": f"Unknown tool '{name}'. Allowed: {', '.join(REGISTRY)}"}
    try:
        return fn(**args)
    except TypeError as e:
        return {"error": f"Wrong arguments for {name}: {e}"}
    except Exception as e:  # noqa: BLE001 - the agent must keep going and report the problem
        return {"error": f"{name} failed: {e}"}

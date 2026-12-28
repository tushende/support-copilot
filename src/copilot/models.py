"""Day 9: typed domain models for the Support Copilot, with Pydantic.

Domain objects (Order, Ticket) describe our data. LLM output schemas (AgentAnswer) describe what we
accept from the model. Both are validated: bad data raises a ValidationError we can catch and report.
"""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

ROOT = Path(__file__).resolve().parents[2]

OrderStatus = Literal["processing", "shipped", "out_for_delivery", "delivered", "delayed", "cancelled", "returned"]


class Order(BaseModel):
    """One customer order, as in data/orders.csv."""

    model_config = ConfigDict(str_strip_whitespace=True)

    order_id: str = Field(pattern=r"^ORD-\d{4}$", description="Format ORD-1234")
    customer: str = Field(min_length=2)
    item: str
    amount_inr: float = Field(ge=0, le=1_000_000)
    status: OrderStatus
    expected_delivery: date | None = None
    courier: str | None = None

    @field_validator("expected_delivery", "courier", mode="before")
    @classmethod
    def empty_is_none(cls, v: Any) -> Any:
        """CSV files give '' for a missing value; treat it as None."""
        return None if v == "" else v


class Ticket(BaseModel):
    """One support ticket, as in data/tickets.csv."""

    ticket_id: str = Field(pattern=r"^TKT-\d{3}$")
    customer: str
    subject: str
    status: Literal["open", "in_progress", "resolved"]
    priority: Literal["high", "medium", "low"]
    last_update: str = ""


class ToolCall(BaseModel):
    """One step of the agent: which tool, with which arguments, and what came back."""

    tool: str
    args: dict[str, Any]
    result: dict[str, Any]


class AgentAnswer(BaseModel):
    """LLM output schema: what we accept from the model as a final answer."""

    answer: str
    tools_used: list[str] = Field(default_factory=list)
    needs_human: bool = False
    reason: str | None = None

    @field_validator("answer")
    @classmethod
    def at_most_80_words(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("answer must not be empty")
        if len(v.split()) > 80:
            raise ValueError("answer must be at most 80 words")
        return v


def load_orders(path: Path | None = None) -> list[Order]:
    """Read data/orders.csv into validated Order objects."""
    with (path or ROOT / "data" / "orders.csv").open(encoding="utf-8", newline="") as f:
        return [Order.model_validate(row) for row in csv.DictReader(f)]


def load_tickets(path: Path | None = None) -> list[Ticket]:
    """Read data/tickets.csv into validated Ticket objects."""
    with (path or ROOT / "data" / "tickets.csv").open(encoding="utf-8", newline="") as f:
        return [Ticket.model_validate(row) for row in csv.DictReader(f)]


# ---------------------------------------------------------------------------
# Lab 4, your turn: add a Pydantic model for the main object of YOUR project below,
# with at least one Field rule and one validator. Then add a test for it in tests/test_models.py.
# ---------------------------------------------------------------------------

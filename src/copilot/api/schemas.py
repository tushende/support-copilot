"""Day 13 Lab 3: what the API accepts (request models) and what it returns (response models).

Request models check the input before our code runs: a wrong type or a too-short subject gives 422.
Response models decide what leaves the API: only these fields, whatever else the database row has.
from_attributes=True lets FastAPI read the fields straight from a SQLAlchemy object (a Ticket row).
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

Status = Literal["open", "in_progress", "resolved"]
Category = Literal["billing", "shipping", "technical", "account", "other"]
Priority = Literal["low", "medium", "high"]
Role = Literal["customer", "agent"]


class TicketIn(BaseModel):
    customer_id: int = Field(gt=0, examples=[1])
    subject: str = Field(min_length=3, max_length=200, examples=["Charged twice for ORD-1001"])
    body: str = Field(min_length=5, max_length=5000, examples=["I was charged Rs 2,499 twice yesterday."])
    order_no: str | None = Field(default=None, max_length=20, examples=["ORD-1001"])
    category: Category | None = None
    priority: Priority | None = None


class StatusUpdate(BaseModel):
    status: Status


class TicketOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    ticket_no: str
    customer_id: int
    order_id: int | None
    subject: str
    body: str
    status: Status
    category: Category | None
    priority: Priority | None
    created_at: datetime
    resolved_at: datetime | None


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    event: str
    at: datetime


class KbHit(BaseModel):
    source: str
    chunk_index: int
    distance: float
    content: str


class ErrorOut(BaseModel):
    """Every error the API returns has this shape (Lab 4)."""

    error: str = Field(examples=["not_found"])
    detail: Any = Field(examples=["ticket TKT-999 not found"])
    request_id: str | None = Field(examples=["3f9a1c2b7d4e"])

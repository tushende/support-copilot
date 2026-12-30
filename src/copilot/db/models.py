"""Day 11 Lab 4: the four tables as Python classes (the ORM: Object Relational Mapping).

Each class is one table, each attribute with Mapped[...] is one column.
    Mapped[str]          a NOT NULL column
    Mapped[str | None]   a column that may be NULL
    relationship(...)    not a column: a way to reach related rows, e.g. ticket.customer.name

These classes describe the same tables as scripts/sql/schema.sql. Alembic compares them with the
database and writes the migration that creates or changes the tables (Lab 4).
"""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

from pgvector.sqlalchemy import Vector
from sqlalchemy import REAL, CheckConstraint, Date, DateTime, ForeignKey, Index, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .. import config
from .base import Base

PLANS = ("basic", "plus", "premium")
ORDER_STATUSES = ("processing", "shipped", "out_for_delivery", "delivered", "delayed", "cancelled", "returned")
TICKET_STATUSES = ("open", "in_progress", "resolved")
CATEGORIES = ("billing", "shipping", "technical", "account", "other")
PRIORITIES = ("low", "medium", "high")
ROLES = ("customer", "agent")  # Day 12: who may read a knowledge-base chunk (customer < agent)


def now() -> datetime:
    return datetime.now(UTC)


def one_of(column: str, values: tuple[str, ...]) -> str:
    """SQL text for a CHECK constraint: column IN ('a', 'b', ...)."""
    return f"{column} IN ({', '.join(repr(v) for v in values)})"


class Customer(Base):
    __tablename__ = "customers"
    __table_args__ = (CheckConstraint(one_of("plan", PLANS), name="plan"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(200), unique=True)
    city: Mapped[str] = mapped_column(String(60))
    plan: Mapped[str] = mapped_column(String(10), default="basic")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

    orders: Mapped[list[Order]] = relationship(back_populates="customer")
    tickets: Mapped[list[Ticket]] = relationship(back_populates="customer")

    def __repr__(self) -> str:
        return f"Customer({self.id}, {self.name!r}, {self.plan})"


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint(one_of("status", ORDER_STATUSES), name="status"),
        CheckConstraint("amount_inr >= 0", name="amount_not_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    order_no: Mapped[str] = mapped_column(String(20), unique=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), index=True)
    item: Mapped[str] = mapped_column(String(120))
    amount_inr: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    status: Mapped[str] = mapped_column(String(20), default="processing")
    courier: Mapped[str | None] = mapped_column(String(30), default=None)
    expected_delivery: Mapped[date | None] = mapped_column(Date, default=None)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

    customer: Mapped[Customer] = relationship(back_populates="orders")
    tickets: Mapped[list[Ticket]] = relationship(back_populates="order")

    def __repr__(self) -> str:
        return f"Order({self.order_no}, {self.item!r}, {self.status})"


class Ticket(Base):
    __tablename__ = "tickets"
    __table_args__ = (
        CheckConstraint(one_of("status", TICKET_STATUSES), name="status"),
        CheckConstraint(one_of("category", CATEGORIES), name="category"),
        CheckConstraint(one_of("priority", PRIORITIES), name="priority"),
        # Day 11 practice: the index from the EXPLAIN experiment (two '=' columns first, the range column last)
        Index("ix_tickets_status_prio_created", "status", "priority", "created_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_no: Mapped[str] = mapped_column(String(20), unique=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), index=True)
    order_id: Mapped[int | None] = mapped_column(ForeignKey("orders.id"), default=None)
    subject: Mapped[str] = mapped_column(String(200))
    body: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="open")
    category: Mapped[str | None] = mapped_column(String(20), default=None)
    priority: Mapped[str | None] = mapped_column(String(10), default=None)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)

    customer: Mapped[Customer] = relationship(back_populates="tickets")
    order: Mapped[Order | None] = relationship(back_populates="tickets")
    # cascade: saving a ticket saves its new events; deleting a ticket deletes its events
    events: Mapped[list[TicketEvent]] = relationship(
        back_populates="ticket", cascade="all, delete-orphan", order_by="TicketEvent.at"
    )

    def __repr__(self) -> str:
        return f"Ticket({self.ticket_no}, {self.status}, {self.priority})"


class TicketEvent(Base):
    __tablename__ = "ticket_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id", ondelete="CASCADE"), index=True)
    event: Mapped[str] = mapped_column(Text)
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

    ticket: Mapped[Ticket] = relationship(back_populates="events")

    def __repr__(self) -> str:
        return f"TicketEvent({self.event!r})"


class KbChunk(Base):
    """Day 12: one chunk of a knowledge-base document, with its embedding, in PostgreSQL.

    content_hash   sha256 of (embedder name + text): the same text with the same embedder is never embedded twice
    min_role       the lowest role allowed to read it: 'customer' (everyone) or 'agent' (support staff only)
    meta           extra facts as JSON, e.g. {"embedder": "gemini-embedding-001/768"}
    embedding      the EMBED_DIM numbers Gemini made for this text (length 1), stored as
                   real[]          with VECTOR_BACKEND=array (default: any PostgreSQL, exact search), or
                   vector(768)     with VECTOR_BACKEND=pgvector, plus an HNSW index (fast, approximate search)
    """

    __tablename__ = "kb_chunks"
    __table_args__: tuple[Any, ...] = (CheckConstraint(one_of("min_role", ROLES), name="min_role"),)
    if config.USE_PGVECTOR:  # the HNSW index exists only with pgvector
        __table_args__ += (
            Index(
                "ix_kb_chunks_embedding_hnsw",
                "embedding",
                postgresql_using="hnsw",
                postgresql_with={"m": 16, "ef_construction": 64},
                postgresql_ops={"embedding": "vector_cosine_ops"},
            ),
        )

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(200), index=True)
    chunk_index: Mapped[int] = mapped_column(Integer)
    content: Mapped[str] = mapped_column(Text)
    content_hash: Mapped[str] = mapped_column(String(64), unique=True)
    min_role: Mapped[str] = mapped_column(String(20), default="customer")
    meta: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    embedding: Mapped[list[float]] = mapped_column(
        Vector(config.EMBED_DIM) if config.USE_PGVECTOR else ARRAY(REAL, dimensions=1)
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

    def __repr__(self) -> str:
        return f"KbChunk({self.source}#{self.chunk_index}, {self.min_role})"


# Tests run on SQLite, which has no vector type: they create only these tables (see tests/test_crud.py)
RELATIONAL_TABLES = [Customer.__table__, Order.__table__, Ticket.__table__, TicketEvent.__table__]

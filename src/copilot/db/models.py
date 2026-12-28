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

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

PLANS = ("basic", "plus", "premium")
ORDER_STATUSES = ("processing", "shipped", "out_for_delivery", "delivered", "delayed", "cancelled", "returned")
TICKET_STATUSES = ("open", "in_progress", "resolved")
CATEGORIES = ("billing", "shipping", "technical", "account", "other")
PRIORITIES = ("low", "medium", "high")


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
        # Practice (after the EXPLAIN experiment): uncomment the next line, add Index to the sqlalchemy import,
        # then:  alembic revision --autogenerate -m "add ticket index"   and   alembic upgrade head
        # Index("ix_tickets_status_prio_created", "status", "priority", "created_at"),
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

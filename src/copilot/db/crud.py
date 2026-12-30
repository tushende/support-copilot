"""Day 11 Lab 4: CRUD functions (Create, Read, Update, Delete) for the support copilot.

The rest of the app (and, from Day 21, the agent's tools) calls these functions; it never writes SQL itself.
Every function gets a Session `s`. Functions that change data end with s.commit(): one business action
= one transaction. If something fails before the commit, nothing of that action is saved.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from decimal import Decimal
from typing import Any

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from .models import CATEGORIES, PRIORITIES, TICKET_STATUSES, Customer, Order, Ticket, TicketEvent, now


# ---------- customers ----------
def create_customer(s: Session, name: str, email: str, city: str, plan: str = "basic") -> Customer:
    c = Customer(name=name, email=email.strip().lower(), city=city, plan=plan)
    s.add(c)
    s.commit()
    return c


def get_customer_by_email(s: Session, email: str) -> Customer | None:
    return s.scalars(select(Customer).where(Customer.email == email.strip().lower())).first()


# ---------- orders ----------
def create_order(
    s: Session,
    customer_id: int,
    order_no: str,
    item: str,
    amount_inr: float | Decimal,
    status: str = "processing",
    courier: str | None = None,
    expected_delivery: date | None = None,
) -> Order:
    o = Order(
        customer_id=customer_id,
        order_no=order_no.strip().upper(),
        item=item,
        amount_inr=Decimal(str(amount_inr)),
        status=status,
        courier=courier,
        expected_delivery=expected_delivery,
    )
    s.add(o)
    s.commit()
    return o


def get_order(s: Session, order_no: str) -> Order | None:
    return s.scalars(select(Order).where(Order.order_no == order_no.strip().upper())).first()


# ---------- tickets ----------
def _next_ticket_no(s: Session) -> str:
    """New tickets get TKT-601, TKT-602 ... (TKT-501 to 505 come from the course data in data/tickets.csv).

    Fine for one user at a time; a real system would let the database hand out numbers (a SEQUENCE).
    """
    numbers = [int(n.split("-")[1]) for n in s.scalars(select(Ticket.ticket_no)) if n.split("-")[-1].isdigit()]
    return f"TKT-{max([600, *numbers]) + 1}"


def create_ticket(
    s: Session,
    customer_id: int,
    subject: str,
    body: str,
    order_no: str | None = None,
    category: str | None = None,
    priority: str | None = None,
) -> Ticket:
    """Create a ticket AND its first event in ONE transaction: both are saved, or neither."""
    if category is not None and category not in CATEGORIES:
        raise ValueError(f"category must be one of {CATEGORIES}")
    if priority is not None and priority not in PRIORITIES:
        raise ValueError(f"priority must be one of {PRIORITIES}")
    order = get_order(s, order_no) if order_no else None
    if order_no and order is None:
        raise ValueError(f"No order {order_no}")
    t = Ticket(
        ticket_no=_next_ticket_no(s),
        customer_id=customer_id,
        order_id=order.id if order else None,
        subject=subject,
        body=body,
        category=category,
        priority=priority,
    )
    t.events.append(TicketEvent(event="created"))  # saved together with the ticket (cascade)
    s.add(t)
    try:
        s.commit()
    except Exception:
        s.rollback()  # undo the half-finished action, so the session can be used again
        raise
    return t


def get_ticket(s: Session, ticket_no: str) -> Ticket | None:
    return s.scalars(select(Ticket).where(Ticket.ticket_no == ticket_no.strip().upper())).first()


def _ticket_filters(
    status: str | None = None,
    priority: str | None = None,
    customer_id: int | None = None,
    q: str | None = None,
) -> list[Any]:
    """The WHERE conditions shared by list_tickets and count_tickets (Day 13: q = text search)."""
    conds: list[Any] = []
    if status:
        conds.append(Ticket.status == status)
    if priority:
        conds.append(Ticket.priority == priority)
    if customer_id:
        conds.append(Ticket.customer_id == customer_id)
    if q:
        pattern = f"%{q.strip()}%"
        conds.append(or_(Ticket.subject.ilike(pattern), Ticket.body.ilike(pattern)))  # ILIKE: ignores case
    return conds


def list_tickets(
    s: Session,
    status: str | None = None,
    priority: str | None = None,
    customer_id: int | None = None,
    limit: int = 50,
    offset: int = 0,
    q: str | None = None,
) -> list[Ticket]:
    """Newest first. Every filter is optional; limit and offset give you pages of results."""
    query = select(Ticket).where(*_ticket_filters(status, priority, customer_id, q))
    query = query.order_by(Ticket.created_at.desc(), Ticket.id.desc())
    return list(s.scalars(query.limit(limit).offset(offset)))


def count_tickets(
    s: Session,
    status: str | None = None,
    priority: str | None = None,
    customer_id: int | None = None,
    q: str | None = None,
) -> int:
    """How many tickets match the same filters (Day 13: the API sends it as the X-Total-Count header)."""
    query = select(func.count(Ticket.id)).where(*_ticket_filters(status, priority, customer_id, q))
    return s.scalar(query) or 0


def update_status(s: Session, ticket_no: str, status: str) -> Ticket | None:
    """Change the status and write an event, in one transaction. Returns None if the ticket does not exist."""
    if status not in TICKET_STATUSES:
        raise ValueError(f"status must be one of {TICKET_STATUSES}")
    t = get_ticket(s, ticket_no)
    if t is None:
        return None
    t.status = status
    t.resolved_at = now() if status == "resolved" else None
    t.events.append(TicketEvent(event=f"status -> {status}"))
    s.commit()
    return t


def delete_ticket(s: Session, ticket_no: str) -> bool:
    """Delete a ticket; its events are deleted with it (cascade). True if something was deleted."""
    t = get_ticket(s, ticket_no)
    if t is None:
        return False
    s.delete(t)
    s.commit()
    return True


# ---------- a reporting query (the kind an agent tool will need) ----------
def unresolved_per_customer(s: Session) -> Sequence[tuple[str, int]]:
    """[(customer name, number of open or in_progress tickets)], biggest first. Same as a GROUP BY in SQL."""
    q = (
        select(Customer.name, func.count(Ticket.id))
        .join(Ticket, Ticket.customer_id == Customer.id)
        .where(Ticket.status != "resolved")
        .group_by(Customer.name)
        .order_by(func.count(Ticket.id).desc(), Customer.name)
    )
    return [(name, count) for name, count in s.execute(q).all()]

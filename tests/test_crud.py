"""Day 11 Lab 4: tests for the CRUD functions. They need NO PostgreSQL:
each test gets a fresh, empty SQLite database in memory, built from the same models.

Run:   python -m pytest tests/test_crud.py -q
"""

import pytest
from sqlalchemy import create_engine, event, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from copilot.db import crud
from copilot.db.base import Base
from copilot.db.models import RELATIONAL_TABLES, Ticket, TicketEvent


@pytest.fixture
def s():
    engine = create_engine("sqlite://")  # in memory: gone when the test ends

    @event.listens_for(engine, "connect")
    def _fk_on(dbapi_conn, _):
        dbapi_conn.execute("PRAGMA foreign_keys=ON")  # SQLite checks foreign keys only when asked

    Base.metadata.create_all(engine, tables=RELATIONAL_TABLES)  # SQLite has no vector type: skip kb_chunks
    with Session(engine, expire_on_commit=False) as session:
        yield session


@pytest.fixture
def customer(s):
    return crud.create_customer(s, "Test User", "Test.User@Example.com", "Pune", "plus")


def test_create_customer_normalises_email(s, customer):
    assert customer.id is not None
    assert crud.get_customer_by_email(s, "test.user@example.com").name == "Test User"


def test_create_ticket_writes_first_event(s, customer):
    t = crud.create_ticket(s, customer.id, "Help", "Something broke", priority="high")
    assert t.ticket_no == "TKT-601"
    assert t.status == "open"
    assert [e.event for e in t.events] == ["created"]


def test_ticket_numbers_go_up(s, customer):
    a = crud.create_ticket(s, customer.id, "A", "a")
    b = crud.create_ticket(s, customer.id, "B", "b")
    assert (a.ticket_no, b.ticket_no) == ("TKT-601", "TKT-602")


def test_ticket_linked_to_order(s, customer):
    crud.create_order(s, customer.id, "ord-3001", "Kettle", 1299)
    t = crud.create_ticket(s, customer.id, "Kettle leaks", "Water everywhere", order_no="ORD-3001")
    assert t.order is not None and t.order.order_no == "ORD-3001"


def test_unknown_order_is_refused(s, customer):
    with pytest.raises(ValueError):
        crud.create_ticket(s, customer.id, "X", "x", order_no="ORD-0000")


def test_update_status_adds_event_and_resolved_at(s, customer):
    t = crud.create_ticket(s, customer.id, "Help", "Broken")
    crud.update_status(s, t.ticket_no, "resolved")
    assert t.status == "resolved" and t.resolved_at is not None
    assert [e.event for e in t.events] == ["created", "status -> resolved"]


def test_update_status_rejects_bad_value(s, customer):
    t = crud.create_ticket(s, customer.id, "Help", "Broken")
    with pytest.raises(ValueError):
        crud.update_status(s, t.ticket_no, "done")


def test_update_unknown_ticket_returns_none(s):
    assert crud.update_status(s, "TKT-999", "resolved") is None


def test_list_tickets_filters(s, customer):
    crud.create_ticket(s, customer.id, "A", "a", priority="high")
    b = crud.create_ticket(s, customer.id, "B", "b", priority="low")
    crud.update_status(s, b.ticket_no, "resolved")
    assert [t.subject for t in crud.list_tickets(s, status="open")] == ["A"]
    assert [t.subject for t in crud.list_tickets(s, priority="low")] == ["B"]
    assert len(crud.list_tickets(s, limit=1)) == 1


def test_failed_create_is_rolled_back(s, customer):
    with pytest.raises(IntegrityError):
        crud.create_ticket(s, 999, "Bad", "no such customer")  # foreign key violation
    assert s.scalars(select(Ticket)).all() == []  # nothing half-saved
    assert s.scalars(select(TicketEvent)).all() == []
    crud.create_ticket(s, customer.id, "Good", "the session still works after the rollback")


def test_delete_ticket_deletes_its_events(s, customer):
    t = crud.create_ticket(s, customer.id, "A", "a")
    crud.update_status(s, t.ticket_no, "in_progress")
    assert crud.delete_ticket(s, t.ticket_no) is True
    assert s.scalars(select(TicketEvent)).all() == []


def test_unresolved_per_customer(s, customer):
    other = crud.create_customer(s, "Other", "other@example.com", "Delhi")
    crud.create_ticket(s, customer.id, "A", "a")
    crud.create_ticket(s, customer.id, "B", "b")
    done = crud.create_ticket(s, other.id, "C", "c")
    crud.update_status(s, done.ticket_no, "resolved")
    assert list(crud.unresolved_per_customer(s)) == [("Test User", 2)]

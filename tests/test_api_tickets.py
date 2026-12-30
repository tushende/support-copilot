"""Day 13: tests for the API. No PostgreSQL and no running server needed.

TestClient calls the app directly in Python. app.dependency_overrides swaps get_db for a session on
an in-memory SQLite database, built from the same models: every test starts with an empty database.
"""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from copilot.api.deps import get_db
from copilot.api.main import create_app
from copilot.api.settings import Settings, get_settings
from copilot.db import crud
from copilot.db.base import Base
from copilot.db.models import RELATIONAL_TABLES


@pytest.fixture
def client() -> Iterator[TestClient]:
    # StaticPool: every request uses the SAME in-memory database (otherwise each connection gets a new, empty one)
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)

    @event.listens_for(engine, "connect")
    def _fk_on(dbapi_conn, _):
        dbapi_conn.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine, tables=RELATIONAL_TABLES)
    with Session(engine, expire_on_commit=False) as s:
        c = crud.create_customer(s, "Test User", "test@example.com", "Pune", "plus")
        crud.create_order(s, c.id, "ORD-1001", "Phone case", 499, status="delivered")

    def test_db() -> Iterator[Session]:
        with Session(engine, expire_on_commit=False) as s:
            yield s

    app = create_app()
    app.dependency_overrides[get_db] = test_db
    with TestClient(app) as tc:
        yield tc


def new_ticket(client: TestClient, **extra) -> dict:
    body = {"customer_id": 1, "subject": "Charged twice", "body": "I was charged twice yesterday.", **extra}
    r = client.post("/tickets", json=body)
    assert r.status_code == 201, r.text
    return r.json()


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_create_returns_201_and_location(client):
    r = client.post(
        "/tickets", json={"customer_id": 1, "subject": "Help please", "body": "My app crashes.", "order_no": "ord-1001"}
    )
    assert r.status_code == 201
    assert r.json()["ticket_no"] == "TKT-601" and r.json()["status"] == "open" and r.json()["order_id"] == 1
    assert r.headers["location"] == "/tickets/TKT-601"


def test_validation_error_has_our_shape(client):
    r = client.post("/tickets", json={"customer_id": 1, "subject": "x", "body": "hi"})
    assert r.status_code == 422
    body = r.json()
    assert body["error"] == "validation_error" and body["request_id"]
    assert [p["field"] for p in body["detail"]] == ["subject", "body"]


def test_unknown_customer_and_order_are_bad_input(client):
    r = client.post("/tickets", json={"customer_id": 99, "subject": "Help me", "body": "Something broke."})
    assert r.status_code == 422 and r.json()["error"] == "bad_input" and "99" in r.json()["detail"]
    r = client.post(
        "/tickets", json={"customer_id": 1, "subject": "Help me", "body": "Something broke.", "order_no": "ORD-9"}
    )
    assert r.status_code == 422 and "ORD-9" in r.json()["detail"]


def test_missing_ticket_is_404_with_request_id(client):
    r = client.get("/tickets/TKT-999", headers={"X-Request-ID": "test-123"})
    assert r.status_code == 404
    assert r.json() == {"error": "not_found", "detail": "ticket TKT-999 not found", "request_id": "test-123"}
    assert r.headers["x-request-id"] == "test-123"


def test_list_filters_pages_and_counts(client):
    for i in range(5):
        new_ticket(client, subject=f"Delivery late {i}", priority="high" if i < 2 else "low")
    r = client.get("/tickets", params={"priority": "high"})
    assert r.headers["x-total-count"] == "2" and len(r.json()) == 2
    r = client.get("/tickets", params={"limit": 2, "offset": 0})
    assert r.headers["x-total-count"] == "5" and len(r.json()) == 2
    page3 = client.get("/tickets", params={"limit": 2, "offset": 4}).json()
    assert len(page3) == 1
    r = client.get("/tickets", params={"q": "LATE 3"})  # ILIKE: any case
    assert [t["subject"] for t in r.json()] == ["Delivery late 3"]


def test_limit_above_the_setting_is_rejected(client):
    assert client.get("/tickets", params={"limit": 101}).status_code == 422
    client.app.dependency_overrides[get_settings] = lambda: Settings(
        "Test", max_page=5, log_level="INFO", embed_offline=True
    )
    r = client.get("/tickets", params={"limit": 10})
    assert r.status_code == 422 and r.json()["detail"] == "limit must be at most 5"


def test_status_change_and_history(client):
    t = new_ticket(client)
    r = client.patch(f"/tickets/{t['ticket_no']}/status", json={"status": "resolved"})
    assert r.status_code == 200 and r.json()["resolved_at"] is not None
    assert client.patch(f"/tickets/{t['ticket_no']}/status", json={"status": "done"}).status_code == 422
    events = client.get(f"/tickets/{t['ticket_no']}/events").json()
    assert [e["event"] for e in events] == ["created", "status -> resolved"]


def test_delete_then_404(client):
    t = new_ticket(client)
    assert client.delete(f"/tickets/{t['ticket_no']}").status_code == 204
    assert client.get(f"/tickets/{t['ticket_no']}").status_code == 404
    assert client.delete(f"/tickets/{t['ticket_no']}").status_code == 404


def test_a_bug_gives_a_safe_500(client):
    r = client.get("/boom")
    assert r.status_code == 500
    assert r.json()["error"] == "internal_error" and r.json()["request_id"]
    assert "password" not in r.text  # the real error message never reaches the client


def test_unknown_url_uses_our_shape(client):
    r = client.get("/nothing-here")
    assert r.status_code == 404 and r.json()["error"] == "not_found"


def test_kb_search_without_pgvector_is_503(client):
    r = client.get("/kb/search", params={"q": "refunds"})
    assert r.status_code == 503 and r.json()["error"] == "unavailable"

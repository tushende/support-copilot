"""Day 11 Lab 4: use the CRUD functions on the 'copilot' database (run 'alembic upgrade head' first).

Run:   python scripts/crud_demo.py

1. create a customer and an order            (Create)
2. create a ticket: ticket + first event in ONE transaction
3. change its status twice                    (Update) - each change writes an event
4. list and read tickets                      (Read)
5. a transaction that fails is rolled back: nothing half-saved
6. a reporting query: unresolved tickets per customer
Safe to run more than once: it reuses the demo customer and order.
"""

import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sqlalchemy.exc import IntegrityError  # noqa: E402

from copilot.db import crud  # noqa: E402
from copilot.db.base import SessionLocal  # noqa: E402
from copilot.db.models import Ticket  # noqa: E402

with SessionLocal() as s:  # one Session = one conversation with the database; closed at the end of the block
    print("1) CREATE a customer and an order")
    c = crud.get_customer_by_email(s, "demo.customer@example.com") or crud.create_customer(
        s, "Demo Customer", "demo.customer@example.com", "Mumbai", "plus"
    )
    o = crud.get_order(s, "ORD-2001") or crud.create_order(
        s, c.id, "ORD-2001", "Wireless mouse", 799, "shipped", "Delhivery", date.today() + timedelta(days=2)
    )
    print(f"   {c}  ->  {o}")

    print("\n2) CREATE a ticket (ticket + 'created' event, one transaction)")
    t = crud.create_ticket(
        s,
        c.id,
        "Mouse not working",
        "The mouse does not connect to my laptop.",
        order_no="ORD-2001",
        category="technical",
        priority="medium",
    )
    print(f"   {t}  for order {t.order.order_no if t.order else None}, customer {t.customer.name}")

    print("\n3) UPDATE the status twice")
    crud.update_status(s, t.ticket_no, "in_progress")
    crud.update_status(s, t.ticket_no, "resolved")
    print(f"   history of {t.ticket_no}:")
    for e in t.events:
        print(f"     {e.at.astimezone():%H:%M:%S}  {e.event}")
    print(f"   resolved_at is set: {t.resolved_at is not None}")

    print("\n4) READ: the 3 newest tickets, then only resolved ones")
    for x in crud.list_tickets(s, limit=3):
        print(f"   {x.ticket_no:<9} {x.status:<12} {x.subject}")
    print(
        f"   resolved tickets of this customer: {[x.ticket_no for x in crud.list_tickets(s, status='resolved', customer_id=c.id)]}"
    )

    print("\n5) A FAILED transaction: a ticket for customer 999 (does not exist)")
    before = s.query(Ticket).count()
    try:
        crud.create_ticket(s, 999, "Broken", "This must fail")
    except IntegrityError as e:
        print(f"   failed as expected: {str(e.orig).splitlines()[0]}")
    after = s.query(Ticket).count()
    print(f"   tickets before: {before}, after: {after}  -> nothing half-saved (rolled back)")

    print("\n6) REPORT: unresolved tickets per customer")
    rows = crud.unresolved_per_customer(s)
    for name, n in rows:
        print(f"   {name:<20} {n}")
    if not rows:
        print("   (none yet - load the course data with: python scripts/seed_db.py)")

print("\nDone. Look at the same data in SQL:")
print('  python scripts/sql_run.py --db copilot -q "SELECT ticket_no, status, subject FROM tickets ORDER BY id"')

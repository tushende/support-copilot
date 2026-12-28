"""Day 11 Lab 4: load the course data (data/orders.csv and data/tickets.csv, used by the Day 8 agent)
into the 'copilot' database through the CRUD functions. Run 'alembic upgrade head' first.

Run:   python scripts/seed_db.py
Safe to run again: rows that already exist (same email, order_no or ticket_no) are skipped.
"""

import csv
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from copilot.db import crud  # noqa: E402
from copilot.db.base import SessionLocal  # noqa: E402
from copilot.db.models import Ticket, TicketEvent  # noqa: E402

CITIES = {
    "Priya Sharma": "Mumbai",
    "Rahul Mehta": "Pune",
    "Anita Rao": "Bengaluru",
    "Vikram Singh": "Delhi",
    "Meera Iyer": "Chennai",
    "Arjun Nair": "Kochi",
    "Sana Khan": "Hyderabad",
    "Kiran Patel": "Ahmedabad",
}


def category_of(subject: str) -> str:
    s = subject.lower()
    if any(w in s for w in ("charged", "refund", "invoice")):
        return "billing"
    if any(w in s for w in ("address", "late", "delivery")):
        return "shipping"
    if "crash" in s:
        return "technical"
    return "other"


def read(name: str) -> list[dict[str, str]]:
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


added = {"customers": 0, "orders": 0, "tickets": 0}
with SessionLocal() as s:

    def customer(name: str):
        email = name.lower().replace(" ", ".") + "@example.com"
        c = crud.get_customer_by_email(s, email)
        if c is None:
            c = crud.create_customer(s, name, email, CITIES.get(name, "Unknown"))
            added["customers"] += 1
        return c

    for row in read("orders.csv"):
        if crud.get_order(s, row["order_id"]) is None:
            exp = date.fromisoformat(row["expected_delivery"]) if row["expected_delivery"] else None
            crud.create_order(
                s,
                customer(row["customer"]).id,
                row["order_id"],
                row["item"],
                row["amount_inr"],
                row["status"],
                row["courier"] or None,
                exp,
            )
            added["orders"] += 1

    for row in read("tickets.csv"):
        if crud.get_ticket(s, row["ticket_id"]) is None:
            t = Ticket(
                ticket_no=row["ticket_id"],
                customer_id=customer(row["customer"]).id,
                subject=row["subject"],
                body=row["last_update"],
                status=row["status"],
                priority=row["priority"],
                category=category_of(row["subject"]),
            )
            t.events.append(TicketEvent(event="created"))
            t.events.append(TicketEvent(event=f"note: {row['last_update']}"))
            s.add(t)
            s.commit()
            added["tickets"] += 1

print("Added:", ", ".join(f"{n} {k}" for k, n in added.items()))
print('Check:  python scripts/sql_run.py --db copilot -q "SELECT order_no, item, status FROM orders ORDER BY order_no"')

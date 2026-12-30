"""Day 13 practice: a smoke test of the running API with httpx (start it first: python scripts/run_api.py).

    python scripts/api_smoke.py
    python scripts/api_smoke.py --base http://127.0.0.1:8001

It makes real HTTP calls, like a client would, and prints OK or FAIL for each expectation.
It creates one ticket and deletes it again at the end, so your data stays as it was.
Exit code 0 = all OK (a CI pipeline can run this after every deployment).
"""

import argparse
import sys

import httpx

ap = argparse.ArgumentParser()
ap.add_argument("--base", default="http://127.0.0.1:8000")
a = ap.parse_args()

failures = 0


def check(name: str, cond: bool, extra: str = "") -> None:
    global failures
    failures += 0 if cond else 1
    print(f"{'OK  ' if cond else 'FAIL'} {name}{'   ' + extra if extra else ''}")


try:
    c = httpx.Client(base_url=a.base, timeout=30)
    c.get("/health")
except httpx.ConnectError:
    sys.exit(f"Cannot reach {a.base}. Is the API running?  python scripts/run_api.py")

r = c.get("/health")
check("1 GET /health -> 200", r.status_code == 200 and r.json() == {"status": "ok"})

r = c.post("/tickets", json={"customer_id": 1, "subject": "Smoke test ticket", "body": "Created by api_smoke.py"})
check("2 POST /tickets -> 201", r.status_code == 201, r.text[:80] if r.status_code != 201 else "")
ticket_no = r.json().get("ticket_no", "TKT-0") if r.status_code == 201 else "TKT-0"
check("3 ... with a Location header", r.headers.get("location") == f"/tickets/{ticket_no}")

r = c.get(f"/tickets/{ticket_no.lower()}")
check("4 GET /tickets/{no} -> 200 (lower case works)", r.status_code == 200 and r.json()["status"] == "open")

r = c.get("/tickets", params={"status": "open", "limit": 2})
total = int(r.headers.get("x-total-count", "-1"))
check(
    "5 GET /tickets?status=open&limit=2 -> 2 rows + X-Total-Count",
    r.status_code == 200 and len(r.json()) <= 2 and total >= 1,
    f"total={total}",
)

r = c.patch(f"/tickets/{ticket_no}/status", json={"status": "resolved"})
check("6 PATCH status -> 200, resolved_at set", r.status_code == 200 and r.json()["resolved_at"] is not None)

r = c.get(f"/tickets/{ticket_no}/events")
check(
    "7 GET events -> created + status -> resolved", [e["event"] for e in r.json()] == ["created", "status -> resolved"]
)

r = c.get("/tickets/TKT-99999")
body = r.json()
check(
    "8 GET a missing ticket -> 404 in our error shape",
    r.status_code == 404 and body.get("error") == "not_found" and body.get("request_id"),
)

r = c.post("/tickets", json={"customer_id": 1, "subject": "x", "body": "too short"})
check(
    "9 POST with a 1-letter subject -> 422 validation_error",
    r.status_code == 422 and r.json().get("error") == "validation_error",
)

r = c.get("/tickets", params={"limit": 500})
check("10 GET ?limit=500 -> 422 (above the maximum page)", r.status_code == 422)

r = c.get("/health", headers={"X-Request-ID": "smoke-123"})
check("11 X-Request-ID comes back", r.headers.get("x-request-id") == "smoke-123")

r = c.delete(f"/tickets/{ticket_no}")
check("12 DELETE -> 204, then GET -> 404", r.status_code == 204 and c.get(f"/tickets/{ticket_no}").status_code == 404)

r = c.get("/kb/search", params={"q": "How long do refunds take?", "k": 2})
if r.status_code == 503:
    print(f"SKIP 13 GET /kb/search -> 503: {r.json().get('detail')}")
else:
    check(
        "13 GET /kb/search -> 200 with 2 hits",
        r.status_code == 200 and len(r.json()) == 2,
        r.json()[0]["source"] if r.status_code == 200 and r.json() else "",
    )

print(f"\n{'ALL OK' if failures == 0 else f'{failures} FAILED'}")
sys.exit(1 if failures else 0)

"""Lab 4 demo (Day 9): type hints, dataclasses, Pydantic models and validation errors.

Run:    python scripts/models_demo.py
Uses:   src/copilot/models.py, data/orders.csv, data/bad_orders.json
"""

import json
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pydantic import ValidationError  # noqa: E402

from copilot.models import AgentAnswer, Order, load_orders, load_tickets  # noqa: E402


def line(title: str) -> None:
    print("\n" + "=" * 78 + f"\n{title}\n" + "-" * 78)


# 1. Type hints: documentation that tools (VS Code, mypy) can check. Python itself does not enforce them.
def total_inr(amounts: list[float]) -> float:
    return sum(amounts)


line("1. Type hints are NOT checked when the program runs")
print("total_inr([100.0, 250.5]) =", total_inr([100.0, 250.5]))
print("total_inr is declared to take a list of floats, but Python still runs it with ints:", total_inr([1, 2]))
print("mypy would catch real mistakes before you run the code (Lab 3).")


# 2. A dataclass: a neat container, but NO validation.
@dataclass
class OrderDC:
    order_id: str
    amount_inr: float


line("2. A dataclass accepts wrong data silently")
bad = OrderDC(order_id="hello", amount_inr="not a number")  # type: ignore[arg-type]
print("OrderDC(order_id='hello', amount_inr='not a number') ->", bad)
print("No error at all. Bad data now travels through your program.")

line("3. Pydantic validates and converts: the 8 orders from data/orders.csv")
orders = load_orders()
for o in orders[:3]:
    print(
        f"  {o.order_id}  {o.status:17}  Rs {o.amount_inr:>8,.2f}  delivery={o.expected_delivery}  ({type(o.amount_inr).__name__}, {type(o.expected_delivery).__name__})"
    )
print(f"  ... {len(orders)} orders and {len(load_tickets())} tickets loaded, all valid.")
print("  The CSV gave text like '2499' and '2026-12-10'; Pydantic turned them into a float and a date.")

line("4. Bad data: every problem is reported, nothing crashes (data/bad_orders.json)")
ok = 0
for i, raw in enumerate(json.loads((ROOT / "data" / "bad_orders.json").read_text(encoding="utf-8")), 1):
    try:
        o = Order.model_validate(raw)
        ok += 1
        print(f"  record {i}: OK      {o.order_id}  amount {o.amount_inr} (from {raw['amount_inr']!r})")
    except ValidationError as e:
        for err in e.errors():
            field = ".".join(str(x) for x in err["loc"])
            print(f"  record {i}: INVALID {field:18} {err['msg']}  (got {err.get('input')!r})")
print(f"  {ok} valid, the rest rejected with a clear reason.")

line("5. LLM output schema: checking what the model returns (AgentAnswer)")
replies = {
    "good": '{"answer": "Your order ORD-1002 has shipped and should arrive on 19 December.", "tools_used": ["get_order_status"]}',
    "not JSON": "Sure! Your order has shipped.",
    "missing answer": '{"tools_used": ["get_order_status"]}',
    "too long": json.dumps({"answer": "word " * 90}),
}
for label, text in replies.items():
    try:
        a = AgentAnswer.model_validate_json(text)
        print(f"  {label:15} OK     answer={a.answer[:50]!r} needs_human={a.needs_human}")
    except ValidationError as e:
        print(f"  {label:15} REJECT {e.errors()[0]['type']}: {e.errors()[0]['msg']}")

line("6. The JSON schema Pydantic sends to Gemini for AgentAnswer")
print(json.dumps(AgentAnswer.model_json_schema(), indent=1)[:600] + "\n  ...")

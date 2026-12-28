"""Day 9: tests for src/copilot/models.py. Add a test for YOUR model at the bottom (Lab 4)."""

from datetime import date

import pytest
from pydantic import ValidationError

from copilot.models import AgentAnswer, Order, load_orders, load_tickets


def test_all_sample_data_is_valid():
    assert len(load_orders()) == 8
    assert len(load_tickets()) == 5


def test_order_converts_types_and_empty_values():
    o = Order.model_validate(
        {
            "order_id": "ORD-1005",
            "customer": "Meera Iyer",
            "item": "Watch",
            "amount_inr": "7499",
            "status": "cancelled",
            "expected_delivery": "",
            "courier": "",
        }
    )
    assert o.amount_inr == 7499.0
    assert o.expected_delivery is None and o.courier is None
    o2 = Order.model_validate(
        {
            "order_id": "ORD-1001",
            "customer": "Priya",
            "item": "Speaker",
            "amount_inr": 1,
            "status": "delivered",
            "expected_delivery": "2026-12-10",
        }
    )
    assert o2.expected_delivery == date(2026, 12, 10)


@pytest.mark.parametrize(
    "field,value", [("order_id", "1001"), ("amount_inr", -5), ("status", "lost"), ("customer", "J")]
)
def test_order_rejects_bad_values(field, value):
    good = {"order_id": "ORD-1001", "customer": "Priya", "item": "Speaker", "amount_inr": 10, "status": "delivered"}
    with pytest.raises(ValidationError):
        Order.model_validate({**good, field: value})


def test_agent_answer_limits_length():
    assert AgentAnswer.model_validate_json('{"answer": "Shipped."}').tools_used == []
    with pytest.raises(ValidationError):
        AgentAnswer(answer="word " * 81)

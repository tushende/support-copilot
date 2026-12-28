"""Day 9: tests for the 8 coding drills. Run:  python -m pytest tests/test_drills.py -q
At the start every test fails with NotImplementedError. Solve one drill, run again, watch it turn green."""

from pathlib import Path

import pytest

from drills.drill_01 import read_csv_rows
from drills.drill_02 import safe_float
from drills.drill_03 import total_amount
from drills.drill_04 import count_by
from drills.drill_05 import load_json_file
from drills.drill_06 import open_high_priority
from drills.drill_07 import extract_json
from drills.drill_08 import validate_orders

D = Path(__file__).resolve().parents[1] / "data" / "drills"
ROOT = D.parents[1]


def test_01_read_csv_rows():
    rows = read_csv_rows(D / "sales.csv")
    assert len(rows) == 6
    assert rows[0] == {"order_id": "ORD-3001", "city": "Mumbai", "channel": "app", "amount_inr": "1499"}
    assert rows[4]["amount_inr"] == "1,250"


@pytest.mark.parametrize(
    "value,default,expected",
    [
        ("1499", 0.0, 1499.0),
        ("1,250", 0.0, 1250.0),
        ("", 0.0, 0.0),
        (None, -1.0, -1.0),
        ("abc", 0.0, 0.0),
        (12, 0.0, 12.0),
    ],
)
def test_02_safe_float(value, default, expected):
    assert safe_float(value, default) == expected


def test_03_total_amount():
    assert total_amount(read_csv_rows(D / "sales.csv")) == 6497.0
    assert total_amount([]) == 0


def test_04_count_by():
    rows = read_csv_rows(D / "sales.csv")
    assert count_by(rows, "city") == {"Mumbai": 3, "Pune": 2, "Delhi": 1}
    assert count_by(rows, "channel") == {"app": 4, "web": 2}


def test_05_load_json_file():
    assert len(load_json_file(D / "tickets.json")) == 5
    assert load_json_file(D / "does_not_exist.json") == []
    with pytest.raises(ValueError, match="broken.json"):
        load_json_file(D / "broken.json")


def test_06_open_high_priority():
    assert open_high_priority(load_json_file(D / "tickets.json")) == ["TKT-602", "TKT-604"]
    assert open_high_priority([]) == []


def test_07_extract_json():
    assert extract_json('Sure! ```json\n{"a": 1}\n```') == {"a": 1}
    assert extract_json('{"order_id": "ORD-1002", "ok": true}') == {"order_id": "ORD-1002", "ok": True}
    with pytest.raises(ValueError):
        extract_json("Sorry, I cannot help with that.")


def test_08_validate_orders():
    good, errors = validate_orders(load_json_file(ROOT / "data" / "bad_orders.json"))
    assert [o.order_id for o in good] == ["ORD-2001"]
    assert len(errors) == 5
    assert errors[0].startswith("row 2: order_id")

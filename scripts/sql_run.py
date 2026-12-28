"""Day 11: run SQL without psql. Works the same with Docker (Route A) and a normal install (Route B).

    python scripts/sql_run.py scripts/sql/practice_queries.sql --list       # show the numbered queries
    python scripts/sql_run.py scripts/sql/practice_queries.sql --pick 1     # run query Q1 only
    python scripts/sql_run.py scripts/sql/practice_queries.sql              # run the whole file
    python scripts/sql_run.py -q "SELECT COUNT(*) FROM tickets"            # one statement
    python scripts/sql_run.py                                              # type SQL yourself (end with ;)
Options:
    --db scratch   which database (default scratch, the practice database; use --db copilot for the app's one)

A file is split into numbered parts by comment lines like  -- Q1 ...  -- E3 ...  -- S2 ...
"""

import argparse
import re
import sys
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from copilot.db.pg import connect  # noqa: E402

MARK = re.compile(r"^--\s*([A-Z]{1,2}\d+)\b\s*(.*)$")


def strip_comments(sql: str) -> str:
    """Remove -- comments (but not a -- that is inside 'quotes')."""
    out = []
    for line in sql.splitlines():
        in_quote = False
        cut = len(line)
        for i, ch in enumerate(line):
            if ch == "'":
                in_quote = not in_quote
            elif ch == "-" and not in_quote and line[i : i + 2] == "--":
                cut = i
                break
        out.append(line[:cut])
    return "\n".join(out)


def statements(sql: str) -> list[str]:
    """Split on ; that are not inside 'quotes'."""
    parts, buf, in_quote = [], [], False
    for ch in strip_comments(sql):
        if ch == "'":
            in_quote = not in_quote
        if ch == ";" and not in_quote:
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    parts.append("".join(buf).strip())
    return [p for p in parts if p]


def sections(text: str) -> list[tuple[str, str, str]]:
    """[(id, title, sql)] for every '-- Q1 title' block in the file."""
    found: list[tuple[str, str, list[str]]] = []
    for line in text.splitlines():
        m = MARK.match(line.strip())
        if m:
            found.append((m.group(1), m.group(2).strip(), []))
        elif found:
            found[-1][2].append(line)
    return [(i, t, "\n".join(body)) for i, t, body in found]


def show(v: object) -> str:
    if v is None:
        return "NULL"
    if isinstance(v, datetime):
        return (v.astimezone() if v.tzinfo else v).strftime("%Y-%m-%d %H:%M")  # shown in your computer's time zone
    if isinstance(v, date):
        return v.isoformat()
    if isinstance(v, Decimal):
        return f"{v:f}".rstrip("0").rstrip(".") if "." in f"{v:f}" else f"{v:f}"
    s = str(v)
    return s if len(s) <= 45 else s[:42] + "..."


def print_table(cols: list[str], rows: list[tuple]) -> None:
    cells = [[show(v) for v in r] for r in rows]
    widths = [max([len(c)] + [len(r[i]) for r in cells]) for i, c in enumerate(cols)]
    print("  " + " | ".join(c.ljust(w) for c, w in zip(cols, widths)))
    print("  " + "-+-".join("-" * w for w in widths))
    for r in cells:
        print("  " + " | ".join(v.ljust(w) for v, w in zip(r, widths)))
    print(f"  ({len(rows)} row{'s' if len(rows) != 1 else ''})")


def run(conn, sql: str) -> None:
    import psycopg

    for st in statements(sql):
        first = " ".join(st.split())
        print(f"\n> {first[:110]}{'...' if len(first) > 110 else ''}")
        try:
            with conn.cursor() as cur:
                cur.execute(st)
                if cur.description is None:  # INSERT / UPDATE / DELETE / CREATE ...
                    print(f"  {cur.statusmessage}")
                    continue
                cols = [d.name for d in cur.description]
                rows = cur.fetchall()
                if cols == ["QUERY PLAN"]:  # EXPLAIN: print the plan as plain lines
                    for (line,) in rows:
                        print("  " + line)
                else:
                    print_table(cols, rows)
        except psycopg.Error as e:
            msg = str(e).strip().splitlines()[0]
            print(f"  ERROR: {msg}")
            if conn.info.transaction_status == psycopg.pq.TransactionStatus.INERROR:
                conn.rollback()
                print("  (the open transaction was rolled back, so nothing in it was saved)")


def interactive(conn) -> None:
    print("Type SQL and end it with ;   Type \\q to quit.")
    buf: list[str] = []
    while True:
        try:
            line = input("sql> " if not buf else "...> ")
        except EOFError:
            break
        if line.strip() in ("\\q", "quit", "exit"):
            break
        buf.append(line)
        if line.rstrip().endswith(";"):
            run(conn, "\n".join(buf))
            buf = []


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Run SQL on the PostgreSQL database without psql.")
    ap.add_argument("file", nargs="?", help="a .sql file")
    ap.add_argument("-q", "--query", help="one SQL statement")
    ap.add_argument("--pick", help="run only this part of the file, e.g. 1 or Q1")
    ap.add_argument("--list", action="store_true", help="list the numbered parts of the file")
    ap.add_argument("--db", default="scratch", help="database name (default scratch)")
    a = ap.parse_args()

    if a.file and (a.list or a.pick):
        parts = sections(Path(a.file).read_text(encoding="utf-8"))
        if not parts:
            sys.exit("This file has no numbered parts (-- Q1 ...).")
        if a.list:
            for i, title, _ in parts:
                print(f"  {i:<4} {title}")
            sys.exit(0)
        want = a.pick.upper()
        match = [p for p in parts if p[0] == want or p[0][1:] == want or p[0] == parts[0][0][0] + want]
        if not match:
            sys.exit(f"No part {a.pick}. Use --list to see them.")
        conn = connect(a.db)
        pid, title, sql = match[0]
        print(f"=== {pid} {title}   (database: {a.db})")
        run(conn, sql)
    else:
        conn = connect(a.db)
        if a.query:
            run(conn, a.query)
        elif a.file:
            print(f"=== {a.file}   (database: {a.db})")
            run(conn, Path(a.file).read_text(encoding="utf-8"))
        else:
            print(f"Connected to database '{a.db}'.")
            interactive(conn)
    conn.close()

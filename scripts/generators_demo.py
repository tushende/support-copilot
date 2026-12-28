"""Day 10 lesson demo: what a generator does. No API calls, no key needed.

Run:   python scripts/generators_demo.py

Part 1  a list builds everything first; a generator hands values over one at a time
Part 2  'yield' pauses the function; next() continues it
Part 3  a pipeline of generators: read lines -> skip empty -> number them (nothing is loaded all at once)
Part 4  memory: a list of 1 million numbers vs a generator of 1 million numbers
"""

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

print("PART 1 - list vs generator")


def squares_list(n):
    out = []
    for i in range(n):
        time.sleep(0.2)
        out.append(i * i)
    return out  # you get NOTHING until all n are ready


def squares_gen(n):
    for i in range(n):
        time.sleep(0.2)
        yield i * i  # hand one value back now, continue from here next time


t = time.perf_counter()
for v in squares_list(5):
    print(f"  list      got {v:2d} at {time.perf_counter() - t:.1f}s")
t = time.perf_counter()
for v in squares_gen(5):
    print(f"  generator got {v:2d} at {time.perf_counter() - t:.1f}s")

print("\nPART 2 - yield pauses, next() continues")


def steps():
    print("    (generator starts)")
    yield "step 1"
    print("    (generator continues after step 1)")
    yield "step 2"
    print("    (generator finishes)")


g = steps()
print("  created the generator - nothing has run yet")
print("  next ->", next(g))
print("  next ->", next(g))
try:
    next(g)
except StopIteration:
    print("  next -> StopIteration: the generator is finished (a for loop stops here by itself)")

print("\nPART 3 - a pipeline: read tickets -> skip empty lines -> number them")


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        for line in f:  # a file is read one line at a time
            yield line.rstrip("\n")


def not_empty(lines):
    for line in lines:
        if line.strip():
            yield line


def numbered(lines):
    for n, line in enumerate(lines, 1):
        yield f"{n:2d}. {line[:70]}"


for row in numbered(not_empty(read_lines(ROOT / "data" / "batch_tickets.txt"))):
    print(" ", row)

print("\nPART 4 - memory")
big_list = [i for i in range(1_000_000)]
big_gen = (i for i in range(1_000_000))  # round brackets = a generator expression
print(f"  list of 1,000,000 numbers: {sys.getsizeof(big_list):>10,} bytes")
print(f"  generator of the same    : {sys.getsizeof(big_gen):>10,} bytes")
print(f"  both give the same sum   : {sum(big_list)} == {sum(big_gen)}")

print("\nLLM streaming works the same way: chat_stream() is a generator that yields pieces of the answer.")

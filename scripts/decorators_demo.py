"""Day 10 lesson demo: what a decorator does. No API calls, no key needed.

Run:   python scripts/decorators_demo.py

Part 1  a decorator written by hand, in 6 lines
Part 2  @timed from our utils module
Part 3  @retry: a 'flaky' function that fails twice, then works
Part 4  @retry does NOT retry an error that will never go away (a wrong API key)
Part 5  @timeout + @retry on an async function that is too slow
"""

import asyncio
import functools
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from copilot.utils import retry, timed, timeout  # noqa: E402

print("PART 1 - a decorator by hand")


def shout(fn):
    @functools.wraps(fn)  # keep the original name and docstring
    def wrapper(*args, **kwargs):
        print(f"  [before calling {fn.__name__}]")
        result = fn(*args, **kwargs)
        print(f"  [after calling {fn.__name__}]")
        return result.upper()

    return wrapper


@shout
def greet(name):
    """Say hello."""
    return f"hello {name}"


print(" ", greet("Priya"))
print("  function name is still:", greet.__name__, "| docstring:", greet.__doc__)

print("\nPART 2 - @timed")


@timed
def slow_add(a, b):
    time.sleep(0.3)
    return a + b


print("  result:", slow_add(2, 3))

print("\nPART 3 - @retry on a flaky function (fails twice with a 503, then works)")
calls = {"n": 0}


@retry(times=3, base_delay=0.2)
def flaky_gemini_call():
    calls["n"] += 1
    if calls["n"] < 3:
        raise RuntimeError("503 UNAVAILABLE: the model is overloaded")
    return "answer from Gemini"


print("  result:", flaky_gemini_call(), f"(after {calls['n']} calls)")

print("\nPART 4 - @retry on an error that will never go away (401 wrong API key)")
calls["n"] = 0


@retry(times=3, base_delay=0.2)
def bad_key_call():
    calls["n"] += 1
    raise PermissionError("401 API key not valid")


try:
    bad_key_call()
except PermissionError as e:
    print(f"  raised at once after {calls['n']} call: {e}   <- retrying would only waste time")

print("\nPART 5 - @retry + @timeout on an async function that takes 2 s (limit 0.5 s)")


@retry(times=2, base_delay=0.2)
@timeout(0.5)
async def slow_tool():
    await asyncio.sleep(2)
    return "never returned"


try:
    asyncio.run(slow_tool())
except TimeoutError as e:
    print(f"  gave up: {e}")

print("\nDone. Open src/copilot/utils.py to see how retry, timed and timeout are written.")

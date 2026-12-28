"""Lab 2 (Day 10): streaming. The answer is printed piece by piece while Gemini is still writing it.

Run:
    python scripts/stream_demo.py
    python scripts/stream_demo.py "Explain our refund policy to a customer in 5 sentences."
    python scripts/stream_demo.py --simulate          # no API call: a fake stream of words

It asks the same question twice:
    1. normal call      you see nothing until the whole answer is ready
    2. streaming call   you see the first words almost at once
and prints the 'time to first word' for both.
"""

import argparse
import sys
import time
from collections.abc import Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from copilot.llm import chat, chat_stream  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument(
    "prompt", nargs="?", default="Write a friendly 5-sentence reply apologising to a customer for a late delivery."
)
ap.add_argument("--simulate", action="store_true", help="no API call: a fake stream")
args = ap.parse_args()

FAKE = (
    "We are really sorry that your order arrived late. We know you were waiting for it, and that is frustrating. "
    "The courier had a delay at the sorting centre. Your parcel is now on its way and should reach you tomorrow. "
    "Thank you for your patience. Support Team"
)


def fake_stream() -> Iterator[str]:
    """A generator: 'yield' hands back one piece, then the function pauses until the loop asks for the next."""
    time.sleep(0.4)  # the model 'thinks' before the first piece
    for word in FAKE.split(" "):
        time.sleep(0.08)
        yield word + " "


def normal() -> tuple[str, float]:
    t = time.perf_counter()
    if args.simulate:
        text = "".join(fake_stream())  # waits for every piece before returning anything
    else:
        text = chat(args.prompt).text
    return text, time.perf_counter() - t


print("1) NORMAL CALL - waiting for the whole answer...")
text, total = normal()
print(text.strip())
print(f"\n   time to first word: {total:.2f}s   (the same as the total: {total:.2f}s)\n")

print("2) STREAMING CALL - printing each piece as it arrives:")
t = time.perf_counter()
first = None
pieces = 0
stream = fake_stream() if args.simulate else chat_stream(args.prompt)
for piece in stream:  # each loop turn gets the next piece from the generator
    if first is None:
        first = time.perf_counter() - t
    pieces += 1
    print(piece, end="", flush=True)  # flush=True: show it now, do not wait for the end of the line
total_stream = time.perf_counter() - t
print(f"\n\n   time to first word: {first or 0:.2f}s   total: {total_stream:.2f}s   pieces received: {pieces}")
print("\nSame answer quality, but with streaming the user starts reading much sooner.")

"""Lab 1 (Day 10): the same prompts, one after another (sequential) and all at once (concurrent).

Run:
    python scripts/bench_async.py                 # 6 prompts, real Gemini calls
    python scripts/bench_async.py --n 10          # 10 prompts (only if your free quota allows)
    python scripts/bench_async.py --simulate      # no API calls: each 'call' just waits 1-3 seconds

It runs the prompts three ways:
    1. sequential          a normal for loop: each call waits for the previous one
    2. concurrent, limit N  asyncio.gather: all calls wait for Gemini at the same time
    3. concurrent, limit 3  the same, but a Semaphore lets only 3 run at once

Writes: outputs/timing_table.md   (today's deliverable)
"""

import argparse
import asyncio
import random
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from copilot import config  # noqa: E402
from copilot.llm import achat, chat  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--n", type=int, default=6, help="number of prompts (default 6)")
ap.add_argument("--limit", type=int, default=3, help="the smaller concurrency limit (default 3)")
ap.add_argument("--model", default=config.GEMINI_MODEL_2, help="model to use (default: GEMINI_MODEL_2, the fast one)")
ap.add_argument("--simulate", action="store_true", help="no API calls: fake calls that wait 1-3 seconds")
args = ap.parse_args()

PROMPTS = [
    f"Give one practical tip (number {i + 1}) for writing clear customer support replies. One sentence."
    for i in range(args.n)
]
random.seed(7)
FAKE_SECONDS = [round(random.uniform(1.0, 3.0), 1) for _ in PROMPTS]  # same fake waits in every run


# ---------- one call, in two styles ----------
def call_sync(i: int) -> str:
    if args.simulate:
        time.sleep(FAKE_SECONDS[i])  # blocking wait: nothing else can run meanwhile
        return f"(simulated answer {i + 1})"
    return chat(PROMPTS[i], model=args.model, temperature=0.7).text


async def call_async(i: int) -> str:
    if args.simulate:
        await asyncio.sleep(FAKE_SECONDS[i])  # non-blocking wait: other calls run meanwhile
        return f"(simulated answer {i + 1})"
    return (await achat(PROMPTS[i], model=args.model, temperature=0.7)).text


# ---------- the three ways ----------
def sequential() -> tuple[float, int]:
    t = time.perf_counter()
    failed = 0
    for i in range(len(PROMPTS)):
        try:
            call_sync(i)
        except Exception as e:  # noqa: BLE001 - count it and go on
            failed += 1
            print(f"   call {i + 1} failed: {str(e)[:80]}")
        print(f"   sequential: call {i + 1}/{len(PROMPTS)} done at {time.perf_counter() - t:5.1f}s")
    return time.perf_counter() - t, failed


async def concurrent(limit: int) -> tuple[float, int]:
    sem = asyncio.Semaphore(limit)  # at most `limit` calls inside the 'async with' block at once
    t = time.perf_counter()

    async def one(i: int) -> bool:
        async with sem:
            try:
                await call_async(i)
                ok = True
            except Exception as e:  # noqa: BLE001
                print(f"   call {i + 1} failed: {str(e)[:80]}")
                ok = False
        print(f"   limit {limit}: call {i + 1} done at {time.perf_counter() - t:5.1f}s")
        return ok

    results = await asyncio.gather(*(one(i) for i in range(len(PROMPTS))))
    return time.perf_counter() - t, results.count(False)


def pause() -> None:
    if not args.simulate:
        print("   (pausing 10 s so the free-tier rate limit can recover)")
        time.sleep(10)


if __name__ == "__main__":
    mode = "SIMULATED (no API calls)" if args.simulate else f"model {args.model}"
    print(f"{len(PROMPTS)} prompts, {mode}\n")

    print("1) SEQUENTIAL")
    seq, f1 = sequential()
    pause()
    print(f"\n2) CONCURRENT, limit {len(PROMPTS)} (all at once)")
    con_all, f2 = asyncio.run(concurrent(len(PROMPTS)))
    pause()
    print(f"\n3) CONCURRENT, limit {args.limit}")
    con_lim, f3 = asyncio.run(concurrent(args.limit))

    rows = [
        ("sequential", seq, f1),
        (f"concurrent, limit {len(PROMPTS)}", con_all, f2),
        (f"concurrent, limit {args.limit}", con_lim, f3),
    ]
    print("\nRESULT")
    print(f"  {'way':<24} {'seconds':>8} {'speed-up':>9} {'failed':>7}")
    for name, sec, failed in rows:
        print(f"  {name:<24} {sec:8.1f} {seq / sec:8.1f}x {failed:7d}")
    if args.simulate:
        print(
            f"\n  The fake calls take {sum(FAKE_SECONDS):.1f}s in total; the slowest one takes {max(FAKE_SECONDS):.1f}s."
        )

    config.OUTPUTS.mkdir(exist_ok=True)
    md = [
        f"# Timing table ({datetime.now():%Y-%m-%d %H:%M})",
        "",
        f"{len(PROMPTS)} prompts, {mode}",
        "",
        "| Way | Seconds | Speed-up vs sequential | Failed calls |",
        "|---|---|---|---|",
        *[f"| {n} | {s:.1f} | {seq / s:.1f}x | {f} |" for n, s, f in rows],
        "",
        f"## Why is limit {args.limit} slower but safer? (write 1 sentence)",
        "",
        "",
    ]
    (config.OUTPUTS / "timing_table.md").write_text("\n".join(md), encoding="utf-8")
    print("\nSaved outputs/timing_table.md. Open it and write the sentence at the bottom.")

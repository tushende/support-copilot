"""Day 10: small reusable helpers, written as decorators.

A decorator wraps a function to add behaviour WITHOUT changing the function's own code:

    @retry(times=3)
    def call_gemini(...): ...

is the same as   call_gemini = retry(times=3)(call_gemini)

Every decorator here works on normal functions AND on async functions.
"""

from __future__ import annotations

import asyncio
import functools
import inspect
import random
import time
from collections.abc import Callable
from typing import Any, TypeVar

F = TypeVar("F", bound=Callable[..., Any])

# Words that appear in the error text of temporary problems: rate limit, overload, timeout, network.
TRANSIENT_HINTS = (
    "429",
    "resource_exhausted",
    "rate limit",
    "500",
    "502",
    "503",
    "504",
    "unavailable",
    "overloaded",
    "timeout",
    "timed out",
    "deadline",
    "connection reset",
    "temporarily",
)


def is_transient(error: BaseException) -> bool:
    """True for errors worth retrying (they may work a moment later).

    False for errors that will fail again every time: a wrong API key (401/403), a bad request (400),
    a validation error in our own code. Retrying those only wastes time and quota.
    """
    if isinstance(error, (TimeoutError, ConnectionError)):
        return True
    text = f"{type(error).__name__} {error}".lower()
    return any(h in text for h in TRANSIENT_HINTS)


def retry(
    times: int = 3,
    base_delay: float = 0.5,
    max_delay: float = 20.0,
    retry_if: Callable[[BaseException], bool] = is_transient,
    verbose: bool = True,
) -> Callable[[F], F]:
    """Try the function up to `times` times. Wait longer after each failure (exponential backoff).

    Waits: base_delay, 2 x base_delay, 4 x base_delay ... (plus a little random 'jitter' so that
    many callers do not all retry at the same moment), never more than max_delay.
    Only errors for which retry_if(error) is True are retried; all others are raised at once.
    """

    def wait_time(attempt: int) -> float:
        return min(max_delay, base_delay * 2**attempt) + random.uniform(0, base_delay / 4)

    def note(fn: Callable[..., Any], attempt: int, error: BaseException, wait: float) -> None:
        if verbose:
            print(
                f"  retry: {fn.__name__} failed (attempt {attempt + 1}/{times}: {str(error)[:60]}); waiting {wait:.1f}s"
            )

    def decorator(fn: F) -> F:
        if inspect.iscoroutinefunction(fn):

            @functools.wraps(fn)
            async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
                for attempt in range(times):
                    try:
                        return await fn(*args, **kwargs)
                    except Exception as e:
                        if attempt == times - 1 or not retry_if(e):
                            raise
                        wait = wait_time(attempt)
                        note(fn, attempt, e, wait)
                        await asyncio.sleep(wait)  # never time.sleep() inside async code
                return None  # not reached: the last attempt either returns or raises

            return async_wrapper  # type: ignore[return-value]

        @functools.wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            for attempt in range(times):
                try:
                    return fn(*args, **kwargs)
                except Exception as e:
                    if attempt == times - 1 or not retry_if(e):
                        raise
                    wait = wait_time(attempt)
                    note(fn, attempt, e, wait)
                    time.sleep(wait)
            return None  # not reached

        return wrapper  # type: ignore[return-value]

    return decorator


def timed(fn: F) -> F:
    """Print how long each call took. functools.wraps keeps the real name and docstring."""
    if inspect.iscoroutinefunction(fn):

        @functools.wraps(fn)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            t = time.perf_counter()
            try:
                return await fn(*args, **kwargs)
            finally:
                print(f"  timed: {fn.__name__} took {time.perf_counter() - t:.2f}s")

        return async_wrapper  # type: ignore[return-value]

    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        t = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            print(f"  timed: {fn.__name__} took {time.perf_counter() - t:.2f}s")

    return wrapper  # type: ignore[return-value]


def timeout(seconds: float) -> Callable[[F], F]:
    """Async functions only: give up with TimeoutError if the call takes longer than `seconds`.

    Put it UNDER @retry so a slow call counts as one failed attempt:
        @retry(times=3)
        @timeout(20)
        async def ask(...): ...
    """

    def decorator(fn: F) -> F:
        if not inspect.iscoroutinefunction(fn):
            raise TypeError("@timeout works on async functions only")

        @functools.wraps(fn)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            try:
                return await asyncio.wait_for(fn(*args, **kwargs), timeout=seconds)
            except TimeoutError:  # asyncio raises the built-in TimeoutError
                raise TimeoutError(f"{fn.__name__} took longer than {seconds}s") from None

        return wrapper  # type: ignore[return-value]

    return decorator

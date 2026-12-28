"""Day 10 Lab 2: tests for the decorators in src/copilot/utils.py. No API calls.

Run:   python -m pytest tests/test_utils.py -q
"""

import asyncio

import pytest

from copilot.utils import is_transient, retry, timed, timeout


def test_retry_succeeds_after_failures():
    calls = {"n": 0}

    @retry(times=3, base_delay=0, verbose=False)
    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise RuntimeError("503 UNAVAILABLE")
        return "ok"

    assert flaky() == "ok"
    assert calls["n"] == 3  # failed twice, worked on the third try


def test_retry_gives_up_after_the_limit():
    calls = {"n": 0}

    @retry(times=2, base_delay=0, verbose=False)
    def always_fails():
        calls["n"] += 1
        raise TimeoutError("timed out")

    with pytest.raises(TimeoutError):
        always_fails()
    assert calls["n"] == 2


def test_retry_does_not_retry_permanent_errors():
    calls = {"n": 0}

    @retry(times=5, base_delay=0, verbose=False)
    def bad_key():
        calls["n"] += 1
        raise PermissionError("401 API key not valid")

    with pytest.raises(PermissionError):
        bad_key()
    assert calls["n"] == 1  # raised at once, no wasted retries


def test_retry_works_on_async_functions():
    calls = {"n": 0}

    @retry(times=3, base_delay=0, verbose=False)
    async def flaky():
        calls["n"] += 1
        if calls["n"] < 2:
            raise RuntimeError("429 RESOURCE_EXHAUSTED")
        return "ok"

    assert asyncio.run(flaky()) == "ok"
    assert calls["n"] == 2


def test_timeout_raises_timeout_error():
    @timeout(0.05)
    async def slow():
        await asyncio.sleep(1)

    with pytest.raises(TimeoutError):
        asyncio.run(slow())


def test_decorators_keep_name_and_docstring():
    @timed
    def add(a, b):
        """Add two numbers."""
        return a + b

    assert add(2, 3) == 5
    assert add.__name__ == "add"
    assert add.__doc__ == "Add two numbers."


@pytest.mark.parametrize(
    "error, expected",
    [
        (RuntimeError("429 RESOURCE_EXHAUSTED"), True),
        (RuntimeError("503 The model is overloaded"), True),
        (TimeoutError(), True),
        (ConnectionError("connection reset"), True),
        (PermissionError("401 API key not valid"), False),
        (ValueError("summary must be at most 20 words"), False),
    ],
)
def test_is_transient(error, expected):
    assert is_transient(error) is expected

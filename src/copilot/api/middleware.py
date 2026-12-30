"""Day 13 Lab 4: code that runs around EVERY request.

For each request it:
  1. takes the caller's X-Request-ID header, or makes a new 12-character id
  2. stores it on request.state, so error messages can include it
  3. runs the route; if the route crashes with an unexpected error, it logs the full stack trace
     (with the id) and sends the client only {"error": "internal_error", "request_id": ...}
  4. adds X-Request-ID to the response and logs one line: method, path, status, duration, id
The same id in the client's error and in the server log is how you find one failed call among thousands.
"""

from __future__ import annotations

import logging
import time
import uuid
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

from .errors import error_body

log = logging.getLogger("copilot.api")


def register_middleware(app: FastAPI) -> None:
    @app.middleware("http")
    async def request_context(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        rid = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
        request.state.request_id = rid
        start = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:  # a bug: never show its details to the client
            log.exception("unhandled error %s %s request_id=%s", request.method, request.url.path, rid)
            response = JSONResponse(status_code=500, content=error_body(request, "internal_error", None))
        ms = (time.perf_counter() - start) * 1000
        response.headers["X-Request-ID"] = rid
        log.info("%s %s -> %s %.0fms request_id=%s", request.method, request.url.path, response.status_code, ms, rid)
        return response

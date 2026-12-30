"""Day 13 Lab 4: one error format for the whole API.

Every error the client sees looks like this, whatever went wrong:
    {"error": "not_found", "detail": "ticket TKT-999 not found", "request_id": "3f9a1c2b7d4e"}

Expected errors (a missing ticket, bad input) are raised as ApiError subclasses in the routes and
turned into JSON here. Validation errors from FastAPI (422) get the same shape. Unexpected errors
(bugs) are caught by the middleware: the client gets a plain 500, the stack trace goes only to the log.
"""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class ApiError(Exception):
    """An error we expect and can explain. Subclasses set the HTTP status and a short error code."""

    status = 400
    code = "bad_request"

    def __init__(self, detail: Any) -> None:
        super().__init__(str(detail))
        self.detail = detail


class NotFound(ApiError):
    status, code = 404, "not_found"

    def __init__(self, what: str, ident: object) -> None:
        super().__init__(f"{what} {ident} not found")


class BadInput(ApiError):
    status, code = 422, "bad_input"


class Unavailable(ApiError):
    status, code = 503, "unavailable"


def error_body(request: Request, error: str, detail: Any) -> dict[str, Any]:
    return {"error": error, "detail": detail, "request_id": getattr(request.state, "request_id", None)}


def register_errors(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def api_error(request: Request, exc: ApiError) -> JSONResponse:
        return JSONResponse(status_code=exc.status, content=error_body(request, exc.code, exc.detail))

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        # FastAPI's own 422 lists every problem; we keep that list but in our shape, one line per field
        # e["loc"] is e.g. ("body", "subject") or ("query", "limit"): drop where it came from, keep the field name
        problems = [
            {"field": ".".join(str(p) for p in e["loc"][1:]) or str(e["loc"][0]), "message": e["msg"]}
            for e in exc.errors()
        ]
        return JSONResponse(status_code=422, content=error_body(request, "validation_error", problems))

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        # e.g. a URL that does not exist (404) or the wrong method (405)
        code = {404: "not_found", 405: "method_not_allowed"}.get(exc.status_code, "http_error")
        return JSONResponse(status_code=exc.status_code, content=error_body(request, code, exc.detail))

"""Day 13: the FastAPI application. Start it with:

    python scripts/run_api.py                       (the easy way)
    uvicorn copilot.api.main:app --reload --app-dir src

Then open http://127.0.0.1:8000/docs (Swagger UI: every endpoint, try it out in the browser).
"""

from __future__ import annotations

import logging

from fastapi import FastAPI

from .errors import register_errors
from .middleware import register_middleware
from .routes import kb, tickets
from .settings import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    app = FastAPI(title=settings.title, version="0.13.0")
    register_errors(app)  # Lab 4: one JSON shape for every error
    register_middleware(app)  # Lab 4: request id, timing, safe 500s
    app.include_router(tickets.router)
    app.include_router(kb.router)

    @app.get("/health", tags=["ops"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/boom", include_in_schema=False)  # Lab 4 only: a route with a bug, to see a safe 500
    def boom() -> None:
        raise RuntimeError("test bug: the database password is copilot")  # must NEVER reach the client

    return app


app = create_app()

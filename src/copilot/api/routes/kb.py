"""Day 13 (joins Day 12 to the API): semantic search in the knowledge base, through pgvector.

    GET /kb/search?q=how long do refunds take&k=3&role=customer

Returns 503 with a clear message if pgvector or the kb_chunks table is not ready, or if the
embedding call fails (no key, quota used up). The rest of the API keeps working either way.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Query

from ...db.vector import similar, vector_ready
from ..deps import AppSettings, DbSession
from ..errors import Unavailable
from ..schemas import ErrorOut, KbHit, Role

router = APIRouter(prefix="/kb", tags=["knowledge base"])


@router.get("/search", response_model=list[KbHit], responses={503: {"model": ErrorOut}})
def search(
    db: DbSession,
    settings: AppSettings,
    q: Annotated[str, Query(min_length=2, max_length=300)],
    k: Annotated[int, Query(ge=1, le=10)] = 3,
    source: str | None = None,
    role: Role = "customer",
) -> list[KbHit]:
    ok, why = vector_ready(db)
    if not ok:
        raise Unavailable(why)
    try:
        rows = similar(db, q, k=k, source=source, role=role, offline=settings.embed_offline)
    except Exception as e:  # noqa: BLE001 - the embedding service failed; say so instead of a 500
        raise Unavailable(f"embedding failed: {str(e)[:120]}") from e
    return [KbHit(source=c.source, chunk_index=c.chunk_index, distance=round(d, 4), content=c.content) for c, d in rows]

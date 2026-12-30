"""Day 12 Lab 2: similarity search in PostgreSQL, plus metadata filters.

similar(s, "how long do refunds take", k=3, source=None, role="customer")
    -> [(KbChunk, distance), ...]   nearest first; distance 0 = same direction, 1 = unrelated, 2 = opposite

The filters are ordinary SQL WHERE clauses in the SAME query as the vector search:
    source  only chunks from one document (e.g. 'refund_policy.md')
    role    'customer' sees only customer chunks; 'agent' sees everything
Two ways to store and search the vectors (VECTOR_BACKEND in .env, see config.py):
  array     cosine distance computed in plain SQL over a real[] column: works on any PostgreSQL.
            Always EXACT: the question is compared with every row. Our vectors have length 1,
            so cosine distance = 1 - (sum of a*b over the 768 pairs of numbers).
  pgvector  the <=> operator and the HNSW index. exact=True switches the index off for this query,
            so the practice can measure how good the fast, approximate index is.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import bindparam, literal_column, select, text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Session
from sqlalchemy.types import REAL

from .. import config
from ..embedder import embed_texts
from .models import ROLES, KbChunk


def allowed_roles(role: str) -> list[str]:
    """'customer' -> ['customer'];  'agent' -> ['customer', 'agent']  (roles are ordered, lowest first)."""
    if role not in ROLES:
        raise ValueError(f"role must be one of {ROLES}")
    return list(ROLES[: ROLES.index(role) + 1])


def distance_expr(qv: list[float]) -> Any:
    """The cosine distance between each row's embedding and the question vector qv, as a SQL column."""
    if config.USE_PGVECTOR:
        return KbChunk.embedding.cosine_distance(qv).label("dist")  # the <=> operator
    # array mode: 1 - dot product in plain SQL; unnest pairs the two arrays number by number
    q = bindparam("qv", value=[float(x) for x in qv], type_=ARRAY(REAL))
    dot = (
        select(literal_column("sum(u.a * u.b)"))
        .select_from(text("unnest(kb_chunks.embedding, :qv) AS u(a, b)").bindparams(q))
        .scalar_subquery()
    )
    return (1 - dot).label("dist")


def similar_to_vector(
    s: Session,
    qv: list[float],
    k: int = 3,
    source: str | None = None,
    role: str = "customer",
    exact: bool = False,
) -> list[tuple[KbChunk, float]]:
    dist = distance_expr(qv)
    if not config.USE_PGVECTOR:
        exact = False  # array search is always exact: there is no index to switch off
    stmt = select(KbChunk, dist).where(KbChunk.min_role.in_(allowed_roles(role))).order_by(dist).limit(k)
    if source:
        stmt = stmt.where(KbChunk.source == source)
    if exact:
        # SET LOCAL lasts until the end of this transaction only; the next query uses the index again
        s.execute(text("SET LOCAL enable_indexscan = off"))
    rows = [(row[0], float(row[1])) for row in s.execute(stmt)]
    if exact:
        s.rollback()  # end the transaction, so the setting is gone (we only read, nothing to save)
    return rows


def similar(
    s: Session,
    query: str,
    k: int = 3,
    source: str | None = None,
    role: str = "customer",
    exact: bool = False,
    offline: bool | None = None,
) -> list[tuple[KbChunk, float]]:
    """Embed the question (RETRIEVAL_QUERY), then return the k nearest chunks the role may see."""
    qv = embed_texts([query], task_type="RETRIEVAL_QUERY", offline=offline)[0]
    return similar_to_vector(s, qv, k=k, source=source, role=role, exact=exact)


def vector_ready(s: Session) -> tuple[bool, str]:
    """(True, '') if vector search can run; otherwise (False, what to do)."""
    try:
        if (
            config.USE_PGVECTOR
            and s.execute(text("SELECT 1 FROM pg_extension WHERE extname = 'vector'")).first() is None
        ):
            return (
                False,
                "VECTOR_BACKEND=pgvector but the extension is not enabled: run python scripts/check_pgvector.py",
            )
        if s.execute(text("SELECT to_regclass('public.kb_chunks')")).scalar() is None:
            return False, "the kb_chunks table does not exist yet: run alembic upgrade head (Lab 1)"
    except Exception as e:  # noqa: BLE001 - e.g. a test database that is not PostgreSQL
        s.rollback()
        return False, f"vector search needs the PostgreSQL database ({type(e).__name__})"
    return True, ""

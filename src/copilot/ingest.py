"""Day 12 Lab 2: an idempotent ingestion pipeline: data/kb/*.md -> chunks -> embeddings -> kb_chunks.

Idempotent = running it twice gives the same result as running it once:
  - a chunk whose text did not change is NOT embedded again (that would cost time and quota)
  - a chunk whose text changed gets a new hash: the new version is embedded, the old one deleted
  - a chunk of a deleted or edited file disappears from the table
The key is content_hash = sha256(embedder name + chunk text): same text + same embedder = same hash.

Run:   python scripts/ingest.py               (Gemini embeddings)
       python scripts/ingest.py --offline     (local embedder, no API calls)
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import delete, select

from . import config
from .chunking import chunk_text
from .db.base import SessionLocal
from .db.models import KbChunk
from .embedder import embed_texts, embedder_name

KB_DIR = config.ROOT / "data" / "kb"
ROLES_FILE = config.ROOT / "data" / "kb_roles.json"  # which documents only agents may read


@dataclass(frozen=True)
class Chunk:
    source: str
    chunk_index: int
    content: str
    min_role: str


def content_hash(embedder: str, text: str) -> str:
    return hashlib.sha256(f"{embedder}\n{text}".encode()).hexdigest()


def load_roles(path: Path = ROLES_FILE) -> dict[str, str]:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def collect_chunks(kb_dir: Path, embedder: str, max_chars: int = 600, overlap: int = 100) -> dict[str, Chunk]:
    """{content_hash: Chunk} for every chunk of every .md file. The same text twice is kept once."""
    roles = load_roles()
    current: dict[str, Chunk] = {}
    for f in sorted(kb_dir.glob("*.md")):
        for i, piece in enumerate(chunk_text(f.read_text(encoding="utf-8"), max_chars, overlap)):
            current.setdefault(content_hash(embedder, piece), Chunk(f.name, i, piece, roles.get(f.name, "customer")))
    return current


def plan(current: set[str], existing: set[str]) -> tuple[set[str], set[str]]:
    """(hashes to add, hashes to delete). Unchanged chunks are in both sets and are left alone."""
    return current - existing, existing - current


def ingest_dir(kb_dir: Path = KB_DIR, offline: bool | None = None) -> dict[str, int | str]:
    name = embedder_name(offline)
    current = collect_chunks(kb_dir, name)
    with SessionLocal() as s:
        existing = set(s.scalars(select(KbChunk.content_hash).where(KbChunk.source != "noise")))
        to_add, to_delete = plan(set(current), existing)
        new = sorted(to_add, key=lambda h: (current[h].source, current[h].chunk_index))
        vectors = embed_texts([current[h].content for h in new], task_type="RETRIEVAL_DOCUMENT", offline=offline)
        for h, vec in zip(new, vectors, strict=True):
            c = current[h]
            s.add(
                KbChunk(
                    source=c.source,
                    chunk_index=c.chunk_index,
                    content=c.content,
                    content_hash=h,
                    min_role=c.min_role,
                    meta={"embedder": name},
                    embedding=vec,
                )
            )
        if to_delete:
            s.execute(delete(KbChunk).where(KbChunk.content_hash.in_(to_delete)))
        s.commit()  # one transaction: all of this run's changes are saved together, or none
    return {
        "embedder": name,
        "files": len({c.source for c in current.values()}),
        "chunks": len(current),
        "added": len(new),
        "deleted": len(to_delete),
        "unchanged": len(current) - len(new),
        "embedded": len(vectors),
    }

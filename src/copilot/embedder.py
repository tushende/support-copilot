"""Day 12: one place that turns texts into vectors for the PostgreSQL vector table.

embed_texts(texts, task_type)  -> list of vectors (lists of EMBED_DIM floats, length 1)
embedder_name()                -> which embedder made them, e.g. "gemini-embedding-001/768" or "offline-hash/768"

Normally Gemini makes the vectors (the same call as Day 5). With EMBED_OFFLINE=1 in .env, or offline=True,
a small local embedder is used instead: it hashes the words of the text into EMBED_DIM numbers.
It needs no key and no quota, so the labs still run when your free quota is used up. It only matches
shared words, not meaning, so its search results are weaker than Gemini's.

Rule: the stored chunks and the question must come from the SAME embedder. That is why the embedder's
name is part of every chunk's content hash (see ingest.py): switch embedder, and every chunk is re-embedded.
"""

from __future__ import annotations

import hashlib
import re

import numpy as np

from . import config

_WORD = re.compile(r"[a-z0-9]+")


def use_offline(offline: bool | None = None) -> bool:
    return config.EMBED_OFFLINE if offline is None else offline


def embedder_name(offline: bool | None = None) -> str:
    model = "offline-hash" if use_offline(offline) else config.GEMINI_EMBED
    return f"{model}/{config.EMBED_DIM}"


def _offline_vector(text: str) -> np.ndarray:
    """Hash every word and every pair of words into one of EMBED_DIM slots ('the hashing trick')."""
    v = np.zeros(config.EMBED_DIM, dtype=np.float32)
    words = _WORD.findall(text.lower())
    grams = words + [f"{a}_{b}" for a, b in zip(words, words[1:])]
    for g in grams:
        h = int(hashlib.md5(g.encode()).hexdigest(), 16)
        v[h % config.EMBED_DIM] += 1.0 if (h >> 64) % 2 else -1.0
    v[0] += 1e-3  # never an all-zero vector (a vector of length 0 has no direction)
    return v / np.linalg.norm(v)


def embed_texts(texts: list[str], task_type: str, offline: bool | None = None) -> list[list[float]]:
    """task_type: RETRIEVAL_DOCUMENT for chunks you store, RETRIEVAL_QUERY for a question."""
    if not texts:
        return []
    if use_offline(offline):
        return [_offline_vector(t).tolist() for t in texts]
    from .llm import embed  # the Day 5 Gemini helper, with its rate-limit retry

    rows = embed(texts, task_type=task_type)  # already length 1; normalised again to be safe
    return [(row / np.linalg.norm(row)).tolist() for row in rows]

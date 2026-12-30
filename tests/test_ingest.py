"""Day 12 Lab 2: the ingestion logic and the offline embedder. No PostgreSQL, no API calls."""

from pathlib import Path

import numpy as np

from copilot.embedder import embed_texts, embedder_name
from copilot.ingest import collect_chunks, content_hash, plan


def test_hash_depends_on_text_and_embedder():
    assert content_hash("gemini/768", "Refunds take 5 days.") == content_hash("gemini/768", "Refunds take 5 days.")
    assert content_hash("gemini/768", "Refunds take 5 days.") != content_hash("gemini/768", "Refunds take 3 days.")
    assert content_hash("gemini/768", "Refunds take 5 days.") != content_hash(
        "offline-hash/768", "Refunds take 5 days."
    )


def test_plan_adds_new_deletes_stale_keeps_unchanged():
    to_add, to_delete = plan(current={"a", "b", "c"}, existing={"b", "c", "old"})
    assert to_add == {"a"} and to_delete == {"old"}
    assert plan({"a", "b"}, {"a", "b"}) == (set(), set())  # a second run changes nothing


def test_collect_chunks_reads_every_file(tmp_path: Path):
    (tmp_path / "one.md").write_text("# One\n\nFirst paragraph.\n\nSecond paragraph.", encoding="utf-8")
    (tmp_path / "two.md").write_text("# Two\n\nOnly paragraph.", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("not markdown: ignored", encoding="utf-8")
    chunks = collect_chunks(tmp_path, "offline-hash/768")
    assert {c.source for c in chunks.values()} == {"one.md", "two.md"}
    assert all(c.min_role == "customer" for c in chunks.values())


def test_identical_text_is_kept_once(tmp_path: Path):
    (tmp_path / "a.md").write_text("Same text in two files.", encoding="utf-8")
    (tmp_path / "b.md").write_text("Same text in two files.", encoding="utf-8")
    assert len(collect_chunks(tmp_path, "offline-hash/768")) == 1


def test_offline_embedder_is_deterministic_and_normalised():
    a, b, c = embed_texts(["refund policy", "refund policy", "delivery areas"], "RETRIEVAL_DOCUMENT", offline=True)
    assert a == b and a != c
    assert len(a) == 768 and abs(np.linalg.norm(a) - 1) < 1e-5
    assert embedder_name(offline=True) == "offline-hash/768"


def test_offline_embedder_finds_shared_words():
    q, near, far = embed_texts(
        ["how long do refunds take", "refunds take 5 business days", "we deliver to Pune and Mumbai"],
        "RETRIEVAL_QUERY",
        offline=True,
    )
    assert np.dot(q, near) > np.dot(q, far)

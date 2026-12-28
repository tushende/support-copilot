"""Our own small tests for the parts of rag.py that need no API key (Lab 3 compares them with Gemini's tests)."""

from copilot.rag import RagAnswer, build_context, build_prompt, cited_files

HITS = [
    {
        "text": "Duplicate charges are refunded in 5 business days.",
        "source": "refund_policy.md",
        "chunk": 0,
        "category": "billing",
        "score": 0.81,
    },
    {
        "text": "Reset links expire after 30 minutes.",
        "source": "password_reset.md",
        "chunk": 0,
        "category": "account",
        "score": 0.42,
    },
]


def test_context_numbers_each_chunk_with_its_source():
    ctx = build_context(HITS)
    assert ctx.startswith("[1] (source: refund_policy.md)")
    assert "[2] (source: password_reset.md)" in ctx


def test_context_when_nothing_found():
    assert build_context([]) == "(no sources found)"


def test_prompt_wraps_sources_and_question_in_delimiters():
    p = build_prompt("  When is my refund?  ", "CTX")
    assert "<sources>\nCTX\n</sources>" in p
    assert p.endswith('Question: """When is my refund?"""')


def test_cited_files_maps_numbers_to_files():
    ans = RagAnswer(answer="Within 5 business days [1].", sources=[1], found=True)
    assert cited_files(ans, HITS) == ["refund_policy.md"]

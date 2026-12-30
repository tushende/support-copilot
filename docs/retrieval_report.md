# Retrieval test report (Day 12)

Name:                    Date:
Embedder: (gemini-embedding-001/768 or offline-hash/768)

## 1. Hit rate (python scripts/retrieval_check_pg.py)

| k | hits (of 20) | hit rate |
|---|---|---|
| 1 |  |  |
| 3 |  |  |
| 5 |  |  |

Two questions that missed, and why (wrong document chunked badly? question too vague? role filter?):
1.
2.

## 2. HNSW versus exact search (python scripts/recall_check.py, with 20,000 noise rows)

| Search | recall@5 | ms per query |
|---|---|---|
| exact (no index) | 1.00 |  |
| HNSW ef_search=10 |  |  |
| HNSW ef_search=40 |  |  |

## 3. Recommendation (3 sentences)
Which k would you use for the copilot's answers, and why?
Which ef_search would you set in production, and why?
At what size would you consider a dedicated vector database instead of pgvector?

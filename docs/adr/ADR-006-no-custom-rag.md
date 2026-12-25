# ADR-006: Use upstream memory and session search; build no RAG/KB

- **Status:** Accepted
- **Provenance:** **Retrospectively inferred** from the code, tests and skill text during the portfolio audit. No contemporaneous design note was found, so the rationale is the author's best reconstruction, not a recorded decision.

## Context
The workload is single-user agent assistance, not corpus Q&A.

## Decision
Rely on curated memory files, SQLite FTS session search and on-demand skills. Do not build a vector store.

## Consequences
+ No extra attack surface or maintenance. - No semantic retrieval over private documents.

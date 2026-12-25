# Memory, Knowledge and Persistence

**This system has no custom knowledge base, no RAG pipeline, no vector database and no custom memory engine.** All of the following are upstream Hermes features that were configured, not built.

| Layer | Mechanism | Evidence |
|---|---|---|
| Curated memory | Two small files injected into every session: agent notes (cap 2,200 chars) and user profile (cap 1,375 chars) | `config.yaml` -> `memory.*` |
| Session history | SQLite (`state.db`, WAL, FTS5 index) with sessions/messages; searchable on demand | schema inspected read-only (12 sessions, 1,571 messages at inspection) |
| Procedural memory | Markdown skills loaded on demand | `skills/` |
| Gateway/router stats | OmniRoute's own SQLite (usage, quota) | [llm-orchestration.md](llm-orchestration.md) |
| (Unused) OmniRoute memory | Tables `memories`, `memory_fts`, `memory_vec_meta` exist in OmniRoute; `memories` has **0 rows** | table row counts |

Privacy: memory files, `state.db`, OmniRoute logs and the Chrome profiles contain personal data and are **excluded** from this repository.

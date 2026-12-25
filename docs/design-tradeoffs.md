# Design Trade-offs

| Decision | Gained | Cost / risk |
|---|---|---|
| Advisory router (plans, doesn't execute) | No deadlocks, no deps, 24 us decisions, easy tests | No runtime failure handling; relies on agent judgement |
| Regex signals instead of an LLM/embedding classifier | Deterministic, transparent, free, testable | Brittle on paraphrase; maintenance of patterns |
| Specificity-first sort | Specific needs beat generic verbs | Priority order in the docstring is not the real order; patterns must be hand-ranked |
| Default-deny gateway with 6 tools | Small attack surface, auditable | Cannot automate anything native; many tasks fall to manual |
| Label-only snapshots | No page text/URLs leak into the model | Very low information; tied to Chrome-internal ids |
| Opaque errors | No policy oracle for an injected prompt | Harder debugging (reasons only in audit log) |
| Refuse concurrent calls rather than queue | No hidden latency, no pile-up | Caller must retry |
| Per-call SHA-256 pin | Detects binary swap | Hard-coded hash needs updates on upgrade; TOCTOU remains |
| Lazy Playwright/UIA (launch per call) | No resident memory (CDP idle ~130 MB) | Cold-start cost every call |
| Single OmniRoute alias `combo-master` | Hermes unaware of providers; failover transparent | Single local point of failure; hides which model answered unless logged |
| Multi-account priority chains | Survives per-account quota exhaustion | Increases provider-ToS and account-management responsibilities (owner's concern) |
| Reuse upstream memory/SQLite instead of custom RAG | Zero maintenance, no extra attack surface | No semantic retrieval beyond FTS and skills |

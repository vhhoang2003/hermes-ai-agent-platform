# LLM Orchestration (OmniRoute)

Hermes talks to **one** OpenAI-compatible endpoint (`http://127.0.0.1:20128/v1`, provider id `omniroute-master`, model `combo-master`, 300k context configured in Hermes). OmniRoute (third-party, MIT, npm `omniroute` 3.8.x) fans out to providers. Everything below was read from the OmniRoute SQLite store in **read-only mode**; credential columns were never selected, and account labels are omitted.

## Topology (as configured)
```mermaid
flowchart TD
    H[Hermes: model=combo-master] --> M{{combo-master<br/>strategy: auto}}
    M --> C[combo-code<br/>priority: A then B]
    M --> L[combo-long-context<br/>priority: C then D]
    M --> R[combo-reasoning<br/>priority: E then F then G]
```
- `combo-master` references three sub-combos (`kind: combo-ref`, `maxComboDepth: 3`) and uses the **`auto`** strategy.
- Each sub-combo uses **`priority`** with an ordered model list across **different providers** (Anthropic-, OpenAI- and Google-family models) and **different accounts**, so one provider's quota exhaustion does not stop the chain.
- Per combo: `maxRetries=1`, `retryDelayMs=2000`, `fallbackDelayMs=0`, `handoffThreshold=0.85`, `maxMessagesForSummary=30`, `trackMetrics=true`.
- A sanitized template is in [`configs/examples/omniroute-combo.example.json`](../configs/examples/omniroute-combo.example.json).

## Implemented vs. available-but-unused (from table contents)
| Capability | State |
|---|---|
| Combos (4), priority + auto strategies, retries | **In use** |
| Provider abstraction (6 providers, 7 connections: OAuth and API-key) | **In use** |
| Per-provider / per-connection circuit breakers | **In use** (6 rows, all CLOSED at inspection; one connection showed a historical failure count of 3) |
| Quota snapshots + reset events | **In use** (1,938 snapshots; windows e.g. 5-hour and weekly) |
| Context handoff / summarization on threshold | **Configured; 1 handoff record** observed |
| Auto context-length discovery | **In use** (19 model context overrides from discovery) |
| API key scoped to `combo/*` only | **In use** (single key; no RPM/day/budget limits set) |
| Semantic cache | Present, **2 rows** - effectively unused |
| Domain fallback chains, budgets, teams, relay tokens, middleware hooks, eval suites, webhooks, A2A tasks, plugin system | **Available, empty/default - not used** |

## Authentication boundaries
Hermes -> OmniRoute: a bearer key stored in Hermes's `.env` (excluded). OmniRoute -> providers: OAuth tokens/API key stored in OmniRoute's own database (excluded; has columns for access/refresh tokens and API keys (whether encrypted at rest was not checked) - a reason that file must never be copied). Only loopback is used for the Hermes<->OmniRoute hop.

## Observed behavior (real gateway logs, **not a controlled benchmark**)
Source: `usage_history` and `call_logs` aggregates, 2026-12-19 to 2026-12-25, a single user's mixed interactive workload on reasoning-class models.
- 638 recorded requests: **594 succeeded, 44 failed (93.1%)**. This includes health-check traffic and a debugging period; it is *not* a SLA.
- Latency of successful requests: **p50 ~4.5 s, p95 ~24 s** (n=594). Median time-to-first-token ~4.1 s. Long tails come from reasoning models and an overloaded provider returning 503 after ~25-34 s.
- Failure classes in `call_logs`: server_error 28, unauthorized 20, rate_limited 12, quota_exhausted 4, unknown 32.
- Stream resilience: 399 responses passed the buffered-stream check; 6 required empty-response retries.
- Serving mix (session model history, 522 rows): requests were served by models from all three provider families, not by a single one, consistent with the `auto` strategy spreading load across sub-combos. Whether this was driven by task type, quota state or failures was **not** analyzed; exact per-model shares are omitted deliberately.

What I did **not** measure: a clean A/B of fallback latency, cost per task, or correctness of `auto` selection.

## Context window management
Two layers: Hermes compression (`threshold 0.5`, `target_ratio 0.2`, protect first 3/last 20 messages - upstream defaults tuned in config) and OmniRoute context handoff at 85% with a 30-message summary. Interaction between the two is not characterized.

## Why this design (documented vs inferred)
See [ADR-003](adr/ADR-003-single-gateway-omniroute.md) and [ADR-004](adr/ADR-004-combo-topology.md).

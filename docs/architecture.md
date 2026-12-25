# Architecture

Layers: (1) **upstream Hermes Agent** (UI, gateway, memory, MCP client); (2) **LLM gateway** (OmniRoute, one alias, multi-provider chains); (3) **MCP integrations** (Google Workspace read-only, Chrome DevTools, desktop gateway); (4) **original execution layer** (router, workflows, bridges, desktop gateway); (5) **skills** (procedural memory).

Diagrams (Mermaid, in [`../architecture/`](../architecture/)): `system-context`, `component-diagram`, `execution-flow` (router), `llm-routing`, `desktop-gateway-sequence`, `mcp-invocation`, `memory-persistence`, `browser-workflow`, `data-flow` (trust boundaries), `deployment`.

Deep dives: [browser router](browser-execution-router.md) · [desktop gateway](desktop-security-gateway.md) · [LLM orchestration](llm-orchestration.md) · [memory](memory-and-persistence.md) · [threat model](threat-model.md).

## Component status
| Component | Status |
|---|---|
| Browser execution router | Implemented, unit-tested |
| Desktop gateway (original) | Implemented, in use, audit-logged; (public refactor) unit-tested only |
| Playwright workflows, UIA bridge, vision bridge | Implemented; only read for this release (not re-executed) |
| OmniRoute topology | Implemented, observed in logs |
| Google Workspace MCP, Chrome DevTools MCP | Third-party, configured and verified earlier |
| Telegram | Upstream feature, enabled; connected at inspection |
| Custom Web UI / RAG / vector DB / KB | **Not implemented** |
| Hardware skills | 1 executed, 12 structure-validated |
| Self-evolution | Upstream clone, experimental, not included |

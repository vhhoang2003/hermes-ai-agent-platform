# ADR-001: Front the desktop CLI with a default-deny gateway

- **Status:** Accepted (in production)
- **Provenance:** **Documented** in the owner's skill/policy text (cited in Decision); rationale otherwise inferred. The `desktop-execution-layer` skill states: "Never register the vendor server directly - it exposes clipboard reads and full desktop writes."

## Context
agent-desktop exposes 75 tools including input injection, clipboard read/write and app launch. Registering its vendor MCP server directly would hand all of that to every future agent session.

## Decision
Register a local MCP server (`guard.py`) instead. It lists and accepts only 6 read-only tools, pins the vendor binary hash, validates the target window as the dedicated automation Chrome, serializes calls, kills after 38 s, and audits tool name/status.

## Consequences
+ Small, auditable attack surface; prompt injection cannot reach desktop writes.
- Desktop automation is effectively read-only; many tasks route to a human. Not a sandbox.

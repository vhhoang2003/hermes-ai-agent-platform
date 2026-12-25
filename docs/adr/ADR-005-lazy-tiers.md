# ADR-005: Launch heavy automation tiers per call and close them

- **Status:** Accepted (in production)
- **Provenance:** **Documented** in the owner's skill/policy text (cited in Decision); rationale otherwise inferred. `chrome-browser-layer` skill: "lazy init".

## Context
Resident browsers cost hundreds of MB on a shared workstation.

## Decision
Playwright and UIA start per invocation and exit; the CDP browser relaunches on demand and may be killed when idle; the guarded desktop tier runs nothing between calls.

## Consequences
+ Low idle footprint (owner-recorded ~130 MB CDP idle vs 837 MB active). - Cold-start latency per call.

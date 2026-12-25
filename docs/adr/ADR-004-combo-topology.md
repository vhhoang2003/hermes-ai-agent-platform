# ADR-004: Task-family sub-combos with priority fallback under an auto master

- **Status:** Accepted (in production)
- **Provenance:** **Retrospectively inferred** from the code, tests and skill text during the portfolio audit. No contemporaneous design note was found, so the rationale is the author's best reconstruction, not a recorded decision. Combo JSON is verified; the reasons for each ordering are not recorded.

## Context
Different work (coding, long context, reasoning) suits different models, and any single provider can exhaust its quota.

## Decision
`combo-master` (auto) references `combo-code`, `combo-long-context`, `combo-reasoning`. Each is a `priority` list across providers/accounts with `maxRetries=1`, 2 s delay and an 85% context-handoff threshold.

## Consequences
+ Cross-provider redundancy. - `auto` selection quality is unmeasured; fallback latency/cost not benchmarked.

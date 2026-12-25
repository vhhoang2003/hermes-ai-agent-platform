# ADR-002: Advisory regex router with specificity-first ordering

- **Status:** Accepted (in production)
- **Provenance:** **Documented** in the owner's skill/policy text (cited in Decision); rationale otherwise inferred. Code comments explain the specificity rule and the "address bar -> uia" example; the advisory design is stated in the module docstring.

## Context
Seven ways to automate a browser/desktop task differ widely in cost, risk and capability. The agent needs a consistent, cheap way to choose, and some intents must be refused.

## Decision
Implement `router.py` as a pure function returning tier, reason, ladder and confirmation flag. Sort matches by `(specificity, rank)` so specific signals beat the generic catch-all. Policy `BLOCKED` patterns are evaluated first. It never executes tools.

## Consequences
+ Deterministic, 24 us, testable (31 cases). - Regex brittleness; no runtime failure feedback; docstring says rank order but code is specificity-first.

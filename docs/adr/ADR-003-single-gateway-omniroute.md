# ADR-003: Single OmniRoute alias in front of all providers

- **Status:** Accepted (in production)
- **Provenance:** **Retrospectively inferred** from the code, tests and skill text during the portfolio audit. No contemporaneous design note was found, so the rationale is the author's best reconstruction, not a recorded decision. The configuration (one provider, one alias) is verified; the motive is inferred.

## Context
Several LLM subscriptions/accounts with different quotas, reset windows and outage patterns.

## Decision
Point Hermes at one OpenAI-compatible endpoint (`combo-master`) and let OmniRoute handle provider selection, retries, quota tracking and circuit breaking. Scope the Hermes key to `combo/*`.

## Consequences
+ Provider changes need no Hermes change; failover is transparent. - Single local dependency; model identity less visible to Hermes; relies on third-party software.

# ADR-007: Discovery via search API, extraction via browser

- **Status:** Accepted (in production)
- **Provenance:** **Documented** in the owner's skill/policy text (cited in Decision); rationale otherwise inferred. Recorded in a design note inside `workflows.mjs` and in the skill.

## Context
Headless search-engine scraping returned zero results or a CAPTCHA (observed).

## Decision
Use the `web_search` tool for discovery; `workflows.mjs` only extracts from supplied URLs. Never attempt to defeat a challenge.

## Consequences
+ Reliable and policy-compliant. - Depends on the search tool's availability.

# Browser Execution Router

**Source:** [`src/browser-router/bridges/router.py`](../src/browser-router/bridges/router.py) · **Tests:** [`src/browser-router/tests/test_router.py`](../src/browser-router/tests/test_router.py)
**Status:** Implemented and unit-tested (31/31). Production reliability is **not** established by these tests (see [testing-and-validation.md](testing-and-validation.md)).

## What it is - and what it is not

A dependency-free **advisory planner**. Given a natural-language task it returns which of seven execution tiers should handle it, why, a fallback ladder, and whether the task needs explicit confirmation or must be refused. **It does not execute anything.** The agent reads the plan and calls the named tool itself. This was a deliberate choice (ADR-002): no runtime dependency, no deadlock risk, instant decisions.

## The seven tiers

| # | Tier | Entry point | Typical cost (observed/declared) | Use for |
|---|---|---|---|---|
| 1 | `api` | Google Workspace MCP, OmniRoute, `web_search` | 0 MB | anything with a documented API; all search/discovery |
| 2 | `cdp` | Chrome DevTools MCP (43 tools) | ~130 MB idle (declared in `TIERS`) | DOM, forms, network, console, Lighthouse |
| 3 | `pw` | Playwright (`channel: chrome`) | ~300 MB transient | request blocking, parallel contexts, `page.pdf()` |
| 4 | `desktop` | guarded agent-desktop MCP ([gateway](desktop-security-gateway.md)) | ~35 MB declared; 4-23 MB measured by owner | read-only native-window existence checks |
| 5 | `uia` | `bridges/uia-bridge.ps1` | ~60 MB transient | omnibox value, tab strip, window chrome |
| 6 | `vision` | `bridges/vision-bridge.py` (screenshot + VLM via gateway) | 0 MB local, high latency | canvas/WebGL, text-in-image |
| 7 | `manual` | ask the user | n/a | login, 2FA, CAPTCHA, payment, any desktop write |

Resource figures marked "declared" are constants in `TIERS`, not measurements from this repo's test run. `bridges/bench-resources.ps1` is the script used to measure them.

## Decision algorithm (as implemented)

```mermaid
flowchart TD
    A[Task text, lower-cased] --> B{Any BLOCKED regex?}
    B -- yes --> X[blocked=true, reason, no tier]
    B -- no --> C[Collect every SIGNALS regex that matches]
    C --> D{none?}
    D -- yes --> E[cdp, specificity 99]
    D -- no --> F[Sort by specificity, then tier rank]
    F --> G[chosen = first]
    E --> G
    G --> H[fallback_order = matched tiers, then remaining of cdp,pw,uia,vision,manual]
    H --> I[requires_confirmation = CONFIRM verb regex]
```

1. **Policy first.** `BLOCKED` patterns (wallets/seed phrases, exporting cookies/tokens/credentials, reading the clipboard, bypassing CAPTCHA/auth/paywalls) return `blocked=true` before any routing.
2. **Signals vote.** ~13 regex signals map phrases to tiers, each with a *specificity* of 10, except the generic browser-verb catch-all (`navigate|open|extract|click|...` -> `cdp`) at 99.
3. **Specificity beats priority.** Sorting is `(specificity, tier rank)`. A specific signal always outranks the catch-all, even when it points at a *lower-priority* tier. Example: "read the address bar" contains "read" but routes to `uia`, not `cdp`. Without this ordering the catch-all would win; the regression suite pins this behavior.
4. **Confirmation is orthogonal.** Verbs such as submit/delete/pay/publish/toggle set `requires_confirmation` regardless of tier.

### Documentation/code mismatch found during audit
The module docstring states a fixed priority order 1->7, but the code selects by *specificity first, rank second*. The docs here describe the code. Also, the docstring's vision tier is numbered 6 in `TIERS` while `vision-bridge.py`'s docstring said "tier 5" (fixed in the public copy).

## Capability detection
There is **no runtime capability probing**. The router does not check whether Chrome is running or an MCP server is registered; tier capabilities are static metadata in `TIERS` (`use_for`, `avoid_when`). Availability checks are done separately (`hermes mcp test ...`, listed in the skill).

## Failure classification and fallback
The router does **not** classify runtime failures. `fallback_order` is a static ladder the agent may walk if a tier fails; deciding *when* to fall back is the agent's judgement, guided by the skill's pitfall list. Treat this as a known limitation, not a feature (roadmap: structured failure reports).

## Workflows (`workflows.mjs`)
Seven read-only Playwright workflows (`research`, `extract`, `price`, `suppliers`, `seo`, `pdf`, `doctext`). Properties verified by reading the source: headless `channel: chrome`; image/font/media requests aborted; browser closed in `finally` (no resident process); output directory configurable via `HERMES_BROWSER_WORKSPACE`. A documented design finding: search engines cannot be scraped headlessly (DuckDuckGo returns 0 results or a CAPTCHA), and bypassing it is forbidden by policy, so **discovery is a tier-1 API job and extraction is the browser's job**.

## Security boundaries
- Page content is declared untrusted data (prompt-injection posture); the router's `note` repeats this on every plan. This is a convention enforced by prompt/skill, not by code.
- The dedicated automation Chrome profile is separate from the user's profiles (not included in this repo).
- Login is deliberately not automated: see [`workflows/authenticated-interaction.md`](../src/browser-router/workflows/authenticated-interaction.md).
- `uia-bridge.ps1` refuses windows whose names match a wallet denylist and exposes `invoke` (a UI write) - it is *less* restricted than the desktop gateway and should be treated as higher risk (see [limitations](limitations.md)).

## Extensibility
Add a tier: add an entry to `TIERS`, add `SIGNALS`/`BLOCKED` patterns, add cases to `CASES`. Regex routing is transparent and cheap but brittle against paraphrase; an embedding or LLM classifier is an obvious (unbuilt) alternative with an extra latency/cost/nondeterminism trade-off ([design-tradeoffs.md](design-tradeoffs.md)).

## Measured routing latency
Measured in this repo (`scripts/benchmark.py`, 6,200 in-process calls): p50 23.6 us, p95 48.0 us. CLI invocation incl. interpreter start-up: p50 83.4 ms (n=30). See [performance.md](performance.md).

# Hermes AI Agent Platform
**Secure Multi-Model Orchestration and Autonomous Execution Infrastructure**

A customized, extended and security-hardened deployment of the open-source [Hermes Agent](https://github.com/NousResearch/hermes-agent). This is **not a new agent framework**: the original engineering here is the *execution and safety layer* around it.

| | |
|---|---|
| **Seven-tier adaptive execution routing** | `router.py` chooses the cheapest safe way to act (API -> CDP -> Playwright -> desktop -> UIA -> vision -> human) and refuses credential, clipboard, wallet and CAPTCHA-bypass intents. **31/31** regression cases pass. |
| **Security-hardened desktop execution** | A default-deny MCP gateway exposes **6 of 75** desktop tools, pins the binary hash, validates window identity, serializes calls, enforces a kill timer and audits every request. **24** unit tests, 1,800/1,800 unauthorized calls rejected in benchmark. |
| **Least-privilege tool access** | Read-only Google scope, isolated automation browser profile, no credential extraction, opaque error responses. |
| **Multi-model LLM orchestration** | One local gateway alias fans out over a 4-combo, 6-provider topology with priority fallback, circuit breakers and quota tracking (observed 594/638 successful upstream calls in one week of real use). |
| **MCP-based integrations** | Google Workspace (read-only), Chrome DevTools (43 tools), guarded desktop (6 tools). |
| **Domain-specific engineering skills** | 13 hardware-verification skills + 2 execution-layer skills. Honest status: 1 executed, 12 structure-validated only. |

> **Honesty notes up front.** Passing unit tests proves *decision logic is stable*, not production reliability. The gateway is a *policy layer, not a sandbox*. Implementation was **AI-assisted** under the owner's design and direction. There is **no custom web UI, RAG pipeline, vector DB or knowledge base** in this project. See [limitations](docs/limitations.md).

## Problem
An autonomous agent that can browse, read mail and drive a desktop is useful and dangerous: prompt injection in any page can become a real action, desktop tools can read the clipboard, hosted LLM quotas fail at inconvenient times, and "just give it a browser" wastes memory. This project answers three questions: *which automation method should be used?*, *what must never be allowed?*, and *how do model outages not stop work?*

## Architecture
```mermaid
flowchart LR
    U([Owner]) --> H[Hermes Agent - upstream]
    H -->|OpenAI-compatible, loopback| OR[OmniRoute - upstream<br/>4 combos, 6 providers]
    H -->|stdio MCP| GW[(Google Workspace<br/>read-only)]
    H -->|stdio MCP| CDP[Chrome DevTools MCP]
    H -->|stdio MCP| G[[Desktop gateway<br/>default-deny, 6 of 75 tools]]
    H -.->|advisory plan| R[[Browser execution router<br/>7 tiers + policy blocklist]]
    R -.-> CDP
    R -.-> PW[Playwright workflows]
    R -.-> UIA[UIA bridge]
    R -.-> V[Vision bridge]
    G --> AD[agent-desktop CLI]
    OR --> P[(LLM providers)]
```
Double-bordered boxes are original work. Ten more diagrams are in [`architecture/`](architecture/); start with [docs/architecture.md](docs/architecture.md).

## Verified results (this repository, reproducible)
| Check | Result |
|---|---|
| Router regression | **PASS 31/31** (fixed task strings; routing decisions only) |
| Gateway unit tests | **24 OK** (fake backend; policy and pipeline only) |
| Unauthorized desktop calls rejected | **1,800 / 1,800** |
| Router decision latency | p50 **23.6 us**, p95 48 us (n = 6,200) |
| Gateway authorization overhead | p50 **0.67 ms**, p95 0.92 ms (n = 6,000) |
| Watchdog kill accuracy (1.0 s timer, synthetic process) | mean 1.008 s (n = 5) |
| RTL lint (Verilator 5.020) | clean |

Single machine, single run; see [performance.md](docs/performance.md) and [testing-and-validation.md](docs/testing-and-validation.md). End-to-end latency, task completion rate and CPU under load are **not benchmarked**.

## Try it (no accounts, no network, Python stdlib only)
```bash
python -m unittest discover -s tests
python examples/demo_router.py     # tier selection and refusals
python examples/demo_gateway.py    # default-deny over MCP JSON-RPC
```
```
'read the value in the address bar'        -> uia     ladder=uia>cdp>pw>vision>manual
'export the session cookies from chrome'   -> BLOCKED (CREDENTIAL POLICY)
desktop_click        -> DENIED     desktop_status -> ALLOWED
```

## My contributions (and what is not mine)
| Area | Upstream | Config / integration | Original design | AI-assisted implementation |
|---|:-:|:-:|:-:|:-:|
| Hermes core, UI, memory, Telegram, OmniRoute, MCP servers | X | | | |
| Provider wiring, combo topology, scoped keys, read-only Google, isolated browser profile | | X | X | |
| Browser execution router, workflows, UIA/vision bridges | | | X | X |
| Desktop security gateway + tests + benchmark | | | X | X |
| Execution-layer and hardware skills | | | X (scope) | X |

Full matrix and authorship statement: [engineering-contributions.md](docs/engineering-contributions.md). Decisions: [ADRs](docs/adr/README.md) (each marked *documented* or *retrospectively inferred*), [trade-offs](docs/design-tradeoffs.md).

## Technical challenges
1. **Agent + desktop safely** - a vendor MCP server with 75 tools including clipboard and input injection; solved with an allowlist gateway ([deep dive](docs/desktop-security-gateway.md), [threat model](docs/threat-model.md)).
2. **A generic verb hiding a specific need** ("read the address bar" looks like generic browsing) - specificity-first ordering ([router](docs/browser-execution-router.md)).
3. **Search engines cannot be scraped headlessly** (0 results / CAPTCHA, measured) - discovery is an API job; bypass is forbidden by policy.
4. **Provider outages** - cross-provider priority chains behind one alias ([LLM orchestration](docs/llm-orchestration.md)).
5. **A real bug found by writing tests** - `$` matching before a trailing newline in an ID validator ([details](docs/testing-and-validation.md)).

## Security and privacy
Only an allow-listed set of files is published; credentials, browser profiles, databases, memory, sessions and account identifiers are excluded. Scan status: see the release report. Details: [security-and-privacy.md](docs/security-and-privacy.md), [SECURITY.md](SECURITY.md). Prompts sent to hosted LLM providers leave the machine - that risk is accepted, not mitigated.

## Current limitations
Windows-only; advisory regex router without runtime failure classification; gateway is not a sandbox and has [documented weaknesses](docs/desktop-security-gateway.md#known-weaknesses-found-while-reading-the-code); public gateway has no live backend wiring; UIA `invoke` is ungated; 12 of 13 hardware skills never executed; no custom UI/RAG/KB. [Full list](docs/limitations.md) - [Roadmap](docs/roadmap.md).

## Repository map
`src/browser-router` · `src/desktop-gateway` · `skills/` · `hardware-lab/` · `architecture/` · `docs/` · `configs/examples/` · `examples/` · `scripts/` · `tests/`

## Third-party acknowledgments
Hermes Agent (Nous Research), OmniRoute, chrome-devtools-mcp, Playwright, agent-desktop (Vercel Labs), workspace-mcp, Verilator, cocotb. None is vendored; see [third-party-attribution.md](docs/third-party-attribution.md). MIT-licensed original work: [LICENSE](LICENSE).

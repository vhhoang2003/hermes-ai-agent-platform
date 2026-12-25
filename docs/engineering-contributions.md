# Engineering Contributions and Authorship

## Authorship statement (please read)
This is a **customized, extended, security-hardened deployment of Hermes Agent**, not a new agent framework. The owner **designed, specified, directed and reviewed** the custom components; **implementation was substantially AI-assisted** (drafted by the Hermes agent and other LLMs under the owner's instructions, then tested and iterated). Skill front-matter reads `author: Hermes Agent` for this reason. Nothing here should be read as hand-typed code unless stated.

## Contribution matrix
| Component | Upstream | Config / integration | Original design + implementation | AI-assisted | Experimental |
|---|:-:|:-:|:-:|:-:|:-:|
| Hermes Agent core, Webapp/Desktop UI, gateway, memory, SQLite sessions | **X** | | | | |
| Telegram channel | **X** (feature) | X (enabled, allow-listed) | | | |
| OmniRoute gateway engine | **X** | | | | |
| OmniRoute combo topology, provider wiring, key scoping | | **X** | design | | |
| google-workspace MCP (read-only, core tier) | **X** | **X** (scope choice, tier, OAuth) | | | |
| chrome-devtools MCP + isolated automation profile | **X** | **X** | | | |
| **Browser execution router** (`router.py`, tests) | | | **X** | **X** | |
| Playwright workflows (`workflows.mjs`) | uses Playwright | | **X** | **X** | |
| UIA bridge, vision bridge, resource bench | | | **X** | **X** | |
| **Desktop security gateway** (`guard.py`; public refactor) | wraps agent-desktop | | **X** | **X** | |
| Gateway test suite, benchmark script (public repo) | | | **X** | **X** | |
| `chrome-browser-layer`, `desktop-execution-layer` skills | | | **X** | **X** | |
| 13 hardware-engineering skills | | | X (scope/direction) | **X** | 12 of 13 un-executed |
| `hardware-lab` (stream FIFO, CDC model, testbench) | | | X | **X** | **X** (small, 4-entry FIFO) |
| Self-evolution tooling | **X** (unmodified clone) | | | | experimental |
| Mermaid/ADR/documentation set | | | X | **X** | |

## Problems solved and decisions made
1. **Giving an agent a desktop without giving it the desktop.** Chose a default-deny gateway over trusting the vendor MCP server (ADR-001).
2. **Choosing the cheapest sufficient automation tier.** Seven tiers, specificity-first routing so a generic verb never hides a specific need (ADR-002).
3. **Search discovery vs scraping.** Measured that headless search engines return nothing or a CAPTCHA; decided discovery is an API job and bypassing is forbidden (workflows.mjs design note).
4. **Provider outages and quotas.** One stable model alias in front of multi-provider, multi-account priority chains (ADR-003/004).
5. **Credential hygiene.** Isolated automation profile, no cookie/credential extraction, login left to the human or a vault (policy doc).
6. **Evidence discipline.** Skills state what they cannot claim (e.g., no synthesis, no timing signoff), tests are labelled with scope.

## Trade-offs
See [design-tradeoffs.md](design-tradeoffs.md).

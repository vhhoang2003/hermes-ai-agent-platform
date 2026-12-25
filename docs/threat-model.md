# Threat Model - Desktop Gateway and Browser Layer

Scope: an autonomous LLM agent with tool access on a single-user Windows workstation. Informal STRIDE-style analysis by the author; **not** an audited or formally verified model. Status column reflects what was tested in this repo.

## Assets
Logged-in user sessions and credentials, clipboard contents, local files, provider quotas/keys, and the integrity of actions taken in the user's name.

## Trust boundaries
1. Untrusted web/document content -> agent context.
2. Agent -> tools (MCP).
3. Gateway -> vendor desktop CLI.
4. Local machine -> external providers (prompts leave the host).

## Threats and mitigations
| # | Threat | Mitigation | Status |
|---|---|---|---|
| T1 | Prompt injection in a page triggers desktop writes | Writes not exposed; denied if called | Unit-tested |
| T2 | Agent reads clipboard secrets | `clipboard_*` not allowlisted; router also blocks clipboard-read intents | Unit-tested |
| T3 | Agent drives the user's real browser/session | Window identity requires automation profile + pipe flag + exe path | Unit-tested (policy). The skill records a live decoy-Chrome refusal by the original gateway; not reproduced here |
| T4 | Swapped/trojaned vendor binary | SHA-256 pin per call | Unit-tested; TOCTOU remains |
| T5 | Hung/runaway child process | 38 s kill timer; benchmark of kill timing | Measured on synthetic process |
| T6 | Parallel calls cause races | Non-blocking lease | Unit-tested in-process |
| T7 | Log injection / sensitive data in logs | Tool name allowlist in log; no args | Unit-tested |
| T8 | Error-message oracle | Single opaque error | Unit-tested |
| T9 | Credential exfiltration via browser automation | Router `BLOCKED` patterns; login is manual; credentials only via a vault on the open page | Pattern-tested; policy by convention |
| T10 | Wallet/financial actions | Router blocklist + UIA wallet-window denylist | Pattern-tested |
| T11 | Provider-side data exposure | Out of scope; prompts are sent to third-party LLM providers | **Unmitigated by design** |
| T12 | Local attacker with user privileges | Out of scope | **Unmitigated** |
| T13 | Router regex bypass by paraphrase | Defense in depth with the gateway; no semantic check | **Known gap**: the router is advisory only |

## Explicit non-goals
Sandboxing, malware containment, multi-user isolation, defense against a compromised OS, formal verification.

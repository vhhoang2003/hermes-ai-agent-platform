# Desktop Security Gateway

**Production original:** a single-file MCP server (`guard.py`, ~5 KB, intentionally terse; not published verbatim because it hard-codes machine paths and a binary hash).
**Public implementation:** [`src/desktop-gateway/`](../src/desktop-gateway/) - a readable, parameterized refactor of the same design with 24 unit tests.
**Status:** original: implemented and in daily use (audit log shows real traffic); public refactor: unit-tested with a fake backend, **not** run against the real desktop CLI.

## Why unrestricted desktop access is dangerous for an agent
`agent-desktop` v1.4.1 exposes **75 tools**, including click/type/key presses, clipboard read/write, launching and closing apps, window moves, notifications, and `sandbox_exec`. Given to an LLM agent directly:
- **Prompt injection becomes action.** Text in any web page or document the agent reads can steer a desktop write.
- **Clipboard is user-global** and often holds passwords; one `clipboard_get` leaks it into model context and provider logs.
- **Blast radius is the whole session**: any foreground app, including the user's logged-in browser.
- **Non-determinism**: a loop that mis-clicks can cause real-world side effects (send, delete, pay).
The vendor MCP server offers no per-tool policy, so the policy must live in front of it.

## Design: default-deny gateway
```mermaid
flowchart LR
    H[Hermes Agent] -->|MCP stdio| G[Gateway]
    G --> P[policy.validate_request]
    P -->|deny| E[opaque error + audit]
    P -->|allow| L[Lease: 1 call at a time]
    L --> V[verify binary SHA-256]
    V --> B[vendor CLI subprocess + kill timer]
    B --> W[window identity checks]
    W --> S[labels only]
    S --> H
```
Sequence diagram: [`architecture/desktop-gateway-sequence.mmd`](../architecture/desktop-gateway-sequence.mmd).

### Controls (each cites where it is implemented)
| Control | Behavior | Evidence |
|---|---|---|
| Default-deny allowlist | Only **6 of 75** tools are listed in `tools/list` *and* callable: `version, status, permissions, list_displays, list_windows, snapshot`. Everything else is denied even if called by name. | `policy.PUBLIC_TOOLS`; deployed `catalog.json` has 75 entries; tests `test_exactly_six_public_tools`, `test_forbidden_tools_denied`, `test_tools_list_exposes_only_allowlist` |
| Schema pinning | Argument keys must match **exactly** (no extras, none missing). `list_windows` only accepts `app="chrome.exe"`; `snapshot` only `window_id` matching `w-[0-9]+`. | `policy.validate_request`; tests incl. Unicode-digit and trailing-newline IDs |
| Least privilege | Read-only. No click/type/clipboard/launch. Snapshot returns **labels** of four known controls, never titles, URLs, or text values; the page `document` subtree is not traversed. | `policy.summarize_controls`; test `test_labels_only_and_document_skipped` |
| Binary integrity | SHA-256 of the vendor executable is compared to a pinned value **on every call**. Not authentication; a TOCTOU gap exists between hash and exec. | `server.verify_binary`; test `test_hash_pin` |
| Process/window identity | A window is accepted only if handle->PID equals process PID, exe path matches, `--remote-debugging-pipe` present, `--user-data-dir` equals the automation profile exactly once, not a `--type=` child, and title is on an allowlist. A decoy Chrome on another profile is refused. | `policy.window_is_automation_chrome`; 7 tests |
| Concurrency | Non-blocking single-holder lease; a concurrent call is **refused, not queued**. | `server.Lease`; test `test_concurrent_call_refused_not_queued` |
| Timeout + forced termination | Watchdog kills the subprocess after 38 s (configurable). Measured: a synthetic 30 s sleeper was killed at 1.008 s mean for a 1.0 s timer (n=5). | `server.SubprocessBackend`; `scripts/benchmark.py` |
| Audit | Append-only JSONL with **tool name and status only**. Non-allowlisted names are recorded as `blocked` so attacker-chosen strings never reach the log. Arguments are never logged. | `server.Audit`; test `test_audit_hides_unknown_tool_names_and_args` |
| Failure containment | Every exception (including bugs) becomes one identical opaque error; the agent cannot probe *why* a call was refused (reasons are in the audit log only). | `server.handle_call`; test `test_backend_exception_fails_closed` |

### Observed production traffic (owner's machine, `audit.jsonl`)
Counts of recorded entries: 4 blocked requests (all denied), 3+3+5+3 successful health/display/permission/version calls, 9 of 11 `list_windows` ok, 8 of 15 `snapshot` ok. The audit log records only tool name and status, so the *reason* for each denial or failure is not recoverable from it. These are small, informal counts - not a benchmark.

## Authorization overhead (measured)
In-process, null backend, audit writing to a temp file (`scripts/benchmark.py`): allowed call p50 **666 us**, p95 924 us (n=6,000); unauthorized call p50 711 us, p95 1.0 ms; 1,800/1,800 unauthorized attempts rejected. Most of this is the audit file append. A real snapshot takes ~1.4 s (owner's earlier measurement recorded in the skill; not reproduced here), so overhead is negligible by comparison. The live desktop path was **not** benchmarked here.

## What this is NOT
- **Not a sandbox.** The vendor CLI runs with the user's full privileges; the gateway only limits which requests reach it.
- **No formal guarantees**, no fuzzing campaign, no independent review. Tests cover the listed cases only.
- Does not defend against a compromised host, a malicious vendor binary with the pinned hash, or a local attacker who can edit the gateway, catalog or audit log.
- Does not stop prompt injection; it removes the desktop-write capability that injection would otherwise abuse.

## Known weaknesses (found while reading the code)
1. TOCTOU between the hash check and process launch.
2. Window validity is a title allowlist (`about:blank`, `New Tab`, `Example Domain`) - fine for a fixed test setup, too brittle for general use.
3. Control labels are keyed on Chrome-internal native ids (`view_1007`...) that can change between Chrome builds.
4. Audit log is unauthenticated, unrotated and writable by the same user.
5. The lease is an in-process lock in the public refactor (the original uses an OS file lock `msvcrt.locking`, which also protects across processes).
6. The original hard-codes paths and the binary hash; the public refactor parameterizes policy but ships no live backend wiring.
7. A watchdog kills the CLI process; it does not kill any grandchildren it may have spawned.

See also [threat-model.md](threat-model.md).

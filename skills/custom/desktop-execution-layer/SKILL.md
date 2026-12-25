---
name: desktop-execution-layer
description: "Use when reading native Chrome UI via agent-desktop MCP."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [desktop, uia, agent-desktop, mcp, accessibility, windows]
    related_skills: [chrome-browser-layer]
---

# Desktop Execution Layer (agent-desktop)

Vercel Labs `agent-desktop` v1.4.1 drives Windows via **UI Automation**. Hermes
reaches it through MCP server `agent-desktop`, which is **not the vendor server**:
it is a local default-deny gateway, `desktop/guard.py`, that fronts the real CLI.

## When to Use

Use when you need to know **whether a native Chrome control exists**, enumerate
the automation browser's native windows, read display topology, or check UIA
adapter health. Also load this before registering or changing the
`agent-desktop` MCP server.

**Do NOT use** for page content (use `chrome-browser-layer`/CDP), for any desktop
write action, for non-Chrome apps, or for the clipboard — none are exposed.

**Tier 4 of the router** (after api, cdp, pw; before uia, vision, manual).
Ask the router first: `python browser/bridges/router.py plan "<task>"`.

## What is actually exposed (6 of 75 commands)

| Tool | Returns |
|---|---|
| `desktop_version`, `desktop_status`, `desktop_permissions` | adapter health, UIA permission state |
| `desktop_list_displays` | display bounds + scale |
| `desktop_list_windows` (`app="chrome.exe"` only) | window ids of the **automation profile only** |
| `desktop_snapshot` (`window_id` only) | `{controls:[...], complete:bool}` |

`desktop_snapshot` deliberately returns **only native control labels**
(`menu`, `extensions`, `omnibox`, `reload`) and never titles, URLs, or text values.
Use it to answer *"does this native control exist?"* — not to read content.

## Hard limits (verified, not assumed)

- **No writes.** click/type/press/scroll/drag are absent from `tools/list` *and*
  denied if called anyway. Desktop writes route to `manual`.
- **Automation Chrome only.** The guard matches HWND→PID, exe path,
  `--remote-debugging-pipe`, and the exact `--user-data-dir`. A decoy Chrome on
  another profile is visible to the raw CLI and **refused** by the guard.
- **Clipboard is never readable** — it is user-global and may hold secrets.
  `clipboard_get` is blocked in the guard *and* in the router's `BLOCKED` list.
- **Headless-only.** Chrome's menu/extensions buttons expose Invoke+Expand but
  **refuse to open without foreground focus**. Menus, side panels, and Gemini
  need explicit user consent for foreground mode → route to `manual`.
- One call at a time (lease lock); 38 s watchdog; EXE sha256 pinned per call.

## Routing rule

| Need | Tier |
|---|---|
| anything inside the page DOM | **cdp** |
| `chrome://settings`, extension management, side panels | **cdp** (they are web UIs) |
| "does native control X exist?", window ids, display topology | **desktop** |
| native omnibox *value*, tab strip, window buttons | **uia** bridge (foreground) |
| any desktop write, any non-Chrome app | **manual** |

Chrome's native UI is mostly a dead end: `chrome://settings` and extension pages
are web content reachable by CDP, so prefer CDP and treat `desktop` as a
read-only existence check.

## Pitfalls

- **The npm `.cmd` shim is broken under git-bash** (MSYS mangles the shebang).
  Call the native binary:
  `$APPDATA/npm/node_modules/agent-desktop/bin/agent-desktop-win32-x64.exe`.
- **Never register the vendor server directly** — it exposes clipboard reads and
  full desktop writes to every future session. Register `guard.py`.
- **`ref_id`s die with the snapshot.** Each `snapshot` mints a new
  `@<snapshot_id>:eN` namespace; old refs return `stale_reference`. Re-snapshot,
  then re-resolve — never reuse a ref across snapshots.
- `desktop_launch` returns the **process**, not the window; poll `list_windows`.
- Guard returns one opaque error for every denial, by design — check
  `desktop/audit.jsonl` to see which rule fired.
- First `hermes mcp test agent-desktop` takes ~11 s (cold interpreter + UIA init).

## Benchmarks

Idle 4.1 MB · peak 22.6 MB · health calls 71–114 ms · native snapshot ~1.4 s ·
0 residual processes after close. Fully lazy: nothing runs between calls.

## Artifacts

| What | Path |
|---|---|
| Guard / MCP entry | `$LOCALAPPDATA/hermes/desktop/guard.py` |
| Full 75-tool catalog | `$LOCALAPPDATA/hermes/desktop/catalog.json` |
| Per-call audit log | `$LOCALAPPDATA/hermes/desktop/audit.jsonl` |
| Capability registry | `$LOCALAPPDATA/hermes/browser/tool-registry.json` (`agent_desktop`) |
| Vendor binary | `$APPDATA/npm/node_modules/agent-desktop/bin/agent-desktop-win32-x64.exe` |

## Verify / rollback

```bash
hermes mcp test agent-desktop            # 6 tools
python browser/tests/test-router.py      # 31/31
```
Rollback: `manage_connections(action="remove", connectors=[{name:"agent-desktop", mcp:true}])`,
then `npm uninstall -g agent-desktop`. Config backup:
`$LOCALAPPDATA/hermes/backups/agent-desktop-20261220/config.yaml.bak`.

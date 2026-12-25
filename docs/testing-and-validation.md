# Testing and Validation

Everything here was run on the author's workstation (Windows 11, 12 logical CPUs, Python 3.13.5, Node 26, Verilator 5.020 in WSL Ubuntu). Rerun with the commands shown.

| Suite | Command | Result | What it proves | What it does **not** prove |
|---|---|---|---|---|
| Router regression | `python src/browser-router/tests/test_router.py` | **PASS 31/31** | Routing/blocking/confirmation decisions for 31 fixed task strings are stable. 6 cases are policy refusals, 3 need confirmation, 3 route to the desktop tier, 3 to `uia` (incl. the "address bar" specificity rule); the rest cover api/cdp/pw/vision/manual | That real browsers/tools succeed; that paraphrases route correctly; production reliability |
| Gateway unit tests | `python src/desktop-gateway/tests/test_gateway.py` | **24 tests OK** | Allowlist, schema pinning, window-identity rules, label-only summaries, lease, hash pin, audit hygiene, fail-closed, MCP protocol edge cases (fake backend) | Behavior against the real vendor CLI or real windows; sandboxing |
| Smoke tests | `python -m unittest discover -s tests` | see CI | Repo wiring: docs links, Mermaid fence syntax, no machine paths | - |
| RTL lint | `wsl -d Ubuntu --exec verilator --lint-only -Wall hardware-lab/rtl/stream_fifo.sv` | exit 0, no warnings | Lint cleanliness | Functional correctness |
| CDC model fixtures | `python -c "import sys;sys.path.insert(0,'hardware-lab/bench');import check;check.fixtures()"` | pass | Gray-code model/arith fixtures | Silicon CDC safety; this is a Python model |
| Benchmarks | `python scripts/benchmark.py` | see [performance.md](performance.md) | Micro-latency of policy code | End-to-end performance |

## A real bug caught by the new tests
While refactoring the gateway for publication, `test_bad_window_ids` failed: the pattern `^w-\d+$` accepts `"w-1\n"` because `$` matches before a trailing newline, and `\d` accepts non-ASCII digits. Fixed by using `fullmatch` with `[0-9]+`, and the test now includes Unicode-digit and U+2028 cases. **The production `guard.py` uses `isdigit()` on the suffix** (which also accepts some non-ASCII digits and has no newline problem because it checks `startswith("w-")` + `isdigit()`); it does not share the `$` flaw, but should be reviewed for the Unicode-digit case. Downstream impact is limited because the id must also match a window the gateway itself listed.

## Methodology and limits
- Synthetic inputs only; no network; no external account touched; no LLM calls.
- Unit tests are deterministic and small; they do not exercise concurrency beyond one overlapping call.
- Live-system claims (audit-log counts, OmniRoute statistics, the owner's desktop benchmarks) are labelled as observations from real logs, not repeatable tests.
- No test of CPU under load, workflow completion rate, or multi-day stability was run: **not benchmarked**.

# Third-Party Attribution and License Audit

Nothing below is vendored into this repository. Each is linked and used as an external dependency. Licenses were read from installed package metadata on the author's machine where marked (pkg) or from upstream project pages (upstream); re-verify before redistribution.

| Component | Role | License | Source |
|---|---|---|---|
| Hermes Agent (Nous Research) v1.0.6 | Agent framework, gateway, memory, desktop/web UI, MCP client | MIT (skill metadata, upstream) | github.com/NousResearch/hermes-agent |
| hermes-agent-self-evolution | DSPy+GEPA skill/prompt evolution (cloned, unmodified, upstream remote intact) | MIT (pkg `pyproject.toml`) | github.com/NousResearch/hermes-agent-self-evolution |
| OmniRoute 3.8.x | Multi-provider LLM gateway | MIT (pkg) | omniroute.online |
| chrome-devtools-mcp 1.17.0 | CDP MCP server (43 tools) | BSD-3-Clause (pkg) | github.com/ChromeDevTools/chrome-devtools-mcp |
| Playwright 1.66.1 | Browser automation library | Apache-2.0 (pkg) | github.com/microsoft/playwright |
| agent-desktop 1.4.1 | Windows UIA CLI wrapped by the gateway | Apache-2.0 (pkg) | Vercel Labs |
| workspace-mcp | Google Workspace MCP server (read-only, core tier) | verify upstream before citing | PyPI `workspace-mcp` |
| Verilator 5.020 | RTL lint/simulation (external tool, not redistributed) | LGPL-3.0 / Artistic-2.0 (upstream) | verilator.org |
| cocotb 1.9.2 | Python testbench library (referenced by `test_stream.py`, not run) | BSD-3-Clause (upstream) | cocotb.org |
| `computer-use` skill | Bundled upstream skill (credited to F. Bonacci / trycua) | MIT (skill metadata) | **Not included** |

## Reference-only sources cited by the hardware lab (not copied)
`lowRISC/style-guides` (prose license not verified), `alexforencich/verilog-axi` (rejected), `fpganinja/taxi` (**CERN-OHL-S-2.0 - study only; copying would impose strong-reciprocal terms**), `ZipCPU/wb2axip` (skidbuffer file Apache-2.0). No code from these is in this repository.

## Licensing of this repository
- Original code, scripts, docs and diagrams: **MIT**, Copyright (c) the repository owner. *Subject to the owner's confirmation of ownership (see [SECURITY.md](../SECURITY.md) and the pre-publication report).*
- The 13 hardware skills carry `license: LicenseRef-Local` in their front-matter; **publishing them under MIT is a decision the owner must confirm**. They are included because they are the owner's directed work, contain no third-party text beyond short citations, and were drafted with AI assistance.
- No upstream test suites, models, binaries, browser profiles or databases are included.

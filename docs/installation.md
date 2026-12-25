# Installation and Reproduction

The public demos and tests need only **Python 3.10+** (standard library; no third-party packages). They do not require Hermes, OmniRoute, Chrome or any account.
```bash
git clone https://github.com/vhhoang2003/hermes-ai-agent-platform && cd hermes-ai-agent-platform
python -m unittest discover -s tests
python src/browser-router/tests/test_router.py          # PASS 31/31
python src/desktop-gateway/tests/test_gateway.py        # 24 tests OK
python examples/demo_router.py && python examples/demo_gateway.py
python scripts/benchmark.py
```
Optional: `workflows.mjs` needs Node 18+ and `npm i playwright` plus a Chrome install; `vision-bridge.py` needs an OpenAI-compatible endpoint and `HERMES_GATEWAY_API_KEY`; the RTL lint needs Verilator 5.x.

Reproducing the **full platform** requires installing Hermes Agent, OmniRoute and the MCP servers listed in [third-party-attribution.md](third-party-attribution.md), then adapting [`configs/examples/`](../configs/examples/). That full path was not re-validated from scratch for this release.

# Reproducible Demonstrations (synthetic data, no network, no accounts)

| # | Demo | Command | Components | Verified result |
|---|---|---|---|---|
| 1 | Route eight synthetic tasks across tiers, incl. two policy refusals | `python examples/demo_router.py` | router | Output matches [`expected-output/demo_router.txt`](../examples/expected-output/demo_router.txt) |
| 2 | Default-deny gateway over MCP JSON-RPC (fake backend) | `python examples/demo_gateway.py` | gateway | 2 allowed, 4 denied incl. `click`, `clipboard_get`, other app, injected id; see [`demo_gateway.txt`](../examples/expected-output/demo_gateway.txt) |
| 3 | Authorization overhead + kill timing | `python scripts/benchmark.py` | gateway | [performance.md](performance.md) |
| 4 | RTL lint + CDC model | see [testing-and-validation.md](testing-and-validation.md) | hardware-lab | lint exit 0; model passes |

**Demo 1 business problem:** an agent must pick the cheapest safe automation method and refuse unsafe ones. **Known limitations:** demos use a fake backend and regex routing; they show policy behavior, not live browser/desktop automation. Live end-to-end runs need the owner's environment and were not recorded as screenshots, to avoid exposing private windows.

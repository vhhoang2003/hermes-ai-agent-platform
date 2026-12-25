# Limitations

- **Windows-only, single-user, single-host.** Paths, UIA, `msvcrt` locking and the PowerShell bridge are Windows-specific.
- **The router is advisory and regex-based**; no failure classification, no capability probing, brittle to paraphrase.
- **The gateway is a policy layer, not a sandbox**; see its known-weaknesses list. The public refactor has no live backend wiring and was only tested with a fake.
- **UIA bridge `invoke` is a UI write** and is not gated by the gateway.
- **Not implemented:** custom web UI, RAG, vector DB, custom knowledge base, custom memory engine.
- **LLM layer depends on third-party providers/accounts**; prompts leave the machine. Observed reliability (93%) comes from uncontrolled logs.
- **Hardware skills:** 12 of 13 un-executed; EDA tools absent; the FIFO is a 4-entry teaching-size design; cocotb test not run; no synthesis/timing/formal.
- **Metrics:** micro-benchmarks only; end-to-end figures are not benchmarked.
- **AI-assisted authorship** (see engineering-contributions).
- The Telegram integration is upstream functionality that was enabled; message round-trips were not tested for this release.

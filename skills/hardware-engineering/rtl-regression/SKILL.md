---
name: rtl-regression
description: Use when testing SystemVerilog FIFOs or stream RTL.
version: 0.1.1
author: Hermes Agent
license: LicenseRef-Local
metadata:
  hermes:
    tags: [rtl, fifo, verilator, cdc]
    related_skills: [test-driven-development]
---
## When to Use
Use for ready/valid FIFO design and scoreboard review. Read hardware-lab/README.md on demand for inventory, sources and limitations.

## Workflow
Define capacity, fall-through, reset polarity, flush and full simultaneous pop policy. Drive away from active edges; sample accepted transfers before NBA. Hold source data and valid through stalls. Compare every valid head against an independent queue, then pop and push. Require full, empty, wrap, simultaneous transfer, reset during traffic and final drain.

## Maintenance
Keep hardware skill sources in skills/hardware-engineering/<name>/SKILL.md. Before updating, preserve the prior version, validate the candidate in isolation, then publish through skill_manage and compare with the registered copy. Do not assume automatic synchronization.

## Verification
From that lab on Windows run `wsl -d Ubuntu --exec verilator --lint-only -Wall rtl/stream_fifo.sv` then `wsl -d Ubuntu --exec python3 -B bench/check.py` for the original baseline only. Require matching hashes, exit zero and all four seed records. Never rehash to bypass drift. Never rebuild without explicit approval for temporary deletion: make automatically removes dependency files. Review all new code first; keep designs local. Use a fresh isolated directory for each approved build.

Report simulated RTL separately from Python models and synthetic reports. For dual clocks check registered Gray pointers, synchronizers, skew and reset release per domain; simulation cannot sign off physical CDC. Never infer synthesis or timing from lint.
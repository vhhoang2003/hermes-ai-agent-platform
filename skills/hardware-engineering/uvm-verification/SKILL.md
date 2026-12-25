---
name: uvm-verification
description: Use when designing UVM agents, sequences or coverage.
version: 0.1.0
author: Hermes Agent
license: LicenseRef-Local
metadata:
  hermes:
    tags: [hardware, uvm-verification]
    related_skills: [rtl-regression]
---
## When to Use
Use when designing UVM agents, sequences or coverage. P2 local review guide; execution requires compatible UVM library and SV simulator.

## Workflow
Define transaction fields and ownership. Connect sequencer to driver, sample accepted transactions in a passive monitor and publish immutable snapshots. Predict expected results independently. Use queues per ordering key; clone reused objects before enqueueing.

## Verification
Check config_db scope and virtual interfaces. Pair get_next_item with item_done. Bound objections and drain outstanding requests before end of test. Cross operation, response, stall and reset bins; inject a mismatch and verify scoreboard failure. Record seed, errors and exclusions.

Keep proprietary files local. Review external code first. No deletion (including temporary files) without permission. Record evidence and separate proposed checks from executed results. No UVM-capable simulator is installed here; Verilator does not run full UVM, so do not claim UVM runs.

Reference starting point: https://github.com/accellera-official/uvm-core

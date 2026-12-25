---
name: cocotb-verification
description: Use when checking cocotb scoreboards and coverage.
version: 0.1.0
author: Hermes Agent
license: LicenseRef-Local
metadata:
  hermes:
    tags: [hardware, cocotb-verification]
    related_skills: [rtl-regression]
---
## When to Use
Use when checking cocotb scoreboards and coverage. P0 local review guide; execution requires cocotb + compatible simulator/VPI.

## Workflow
Drive away from active edges. For a synchronous stream, capture settled valid, ready and data before the sampling edge; commit only on handshake. Use ReadOnly for post-update values, not to reconstruct a just-consumed beat. Define reset flush semantics. Keep pending input stable through stalls.

## Verification
Randomize backpressure; check a queue on every valid output. Cover full, empty, wrap, stalled and simultaneous transfers. Force an erroneous payload to confirm detection. Bound the drain and fail unresolved control values. Record seed and test XML. Local bench/test_stream.py targets 1.9.2; import is not simulation.

Keep proprietary files local. Review external code first. No deletion (including temporary files) without permission. Record evidence and separate proposed checks from executed results.

Reference starting point: https://docs.cocotb.org/en/stable/

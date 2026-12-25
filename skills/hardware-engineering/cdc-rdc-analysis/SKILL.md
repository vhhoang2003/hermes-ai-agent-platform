---
name: cdc-rdc-analysis
description: Use when reviewing CDC, RDC or asynchronous FIFOs.
version: 0.1.0
author: Hermes Agent
license: LicenseRef-Local
metadata:
  hermes:
    tags: [hardware, cdc-rdc-analysis]
    related_skills: [rtl-regression]
---
## When to Use
Use when reviewing CDC, RDC or asynchronous FIFOs. P0 local review guide; execution requires clock/reset map, CDC reports and constraints.

## Workflow
Classify levels, pulses, coherent buses and reset domains separately. Use destination synchronizers for levels; require pulse capture guarantees or handshake. For depth 2^N async FIFO use N+1 bit pointers and registered Gray crossings. Compare next local Gray against synchronized remote Gray for registered flags, inverting the top two remote bits for full.

## Verification
Check source single-bit transitions, not skipped destination samples. Inspect bus skew constraints, synchronizer fanout and reconvergence. Check recovery/removal and per-domain release. Test stopped clocks, independent reset and loss policy. A digital model cannot certify metastability safety.

Keep proprietary files local. Review external code first. No deletion (including temporary files) without permission. Record evidence and separate proposed checks from executed results.

Reference starting point: https://github.com/fpganinja/taxi

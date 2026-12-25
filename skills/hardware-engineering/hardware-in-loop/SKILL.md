---
name: hardware-in-loop
description: Use when planning FPGA board or hardware-in-loop tests.
version: 0.1.0
author: Hermes Agent
license: LicenseRef-Local
metadata:
  hermes:
    tags: [hardware, hardware-in-loop]
    related_skills: [rtl-regression]
---
## When to Use
Use when planning FPGA board or hardware-in-loop tests. P2 local review guide; execution requires board manual, approved image, instruments and recovery plan.

## Workflow
Default to offline planning. Identify board revision and serial, rail limits, jumpers, pin directions, expected clocks, image digest and known-good fallback. Define safe idle and abort thresholds. Require explicit authorization before powering, programming, resetting or driving IO.

## Verification
Start with identity and heartbeat, then bounded loopback and known vectors. Compare sequence numbers, counts and CRC. Capture voltage, temperature, logs and timeout. Stop at unexpected current, heat or contention; follow board safety procedure. Report unexecuted steps separately.

Keep proprietary files local. Review external code first. No deletion (including temporary files) without permission. Record evidence and separate proposed checks from executed results. No board interface is configured here; plans stay unexecuted until the user authorizes lab actions.

Reference starting point: https://docs.amd.com/

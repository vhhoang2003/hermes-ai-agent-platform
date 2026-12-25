---
name: axi-verification
description: Use when checking AXI4, AXI4-Lite or AXI4-Stream.
version: 0.1.0
author: Hermes Agent
license: LicenseRef-Local
metadata:
  hermes:
    tags: [hardware, axi-verification]
    related_skills: [rtl-regression]
---
## When to Use
Use when checking AXI4, AXI4-Lite or AXI4-Stream. P0 local review guide; execution requires applicable Arm specification + trace or simulator.

## Workflow
Identify protocol and widths before checking. On each channel count VALID and READY together only; require stable VALID and payload until accepted. Pair independent AW and W in order for Lite. For AXI4 track outstanding requests and responses per ID, burst type, AxLEN+1 beats, LAST and 4 KiB boundaries. No write data interleaving in AXI4.

## Verification
Exercise W before AW and vice versa, delayed BREADY/RREADY, byte strobes and reset. Detect premature responses and duplicate completions. For streams check enabled TKEEP and TLAST with stalled final beats; compare accepted byte order across width converters. Never infer memory-mapped compliance from a stream test.

Keep proprietary files local. Review external code first. No deletion (including temporary files) without permission. Record evidence and separate proposed checks from executed results.

Reference starting point: https://developer.arm.com/Architectures/AMBA

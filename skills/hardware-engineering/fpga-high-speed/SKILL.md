---
name: fpga-high-speed
description: Use when debugging PCIe, DDR, Ethernet or FPGA DMA.
version: 0.1.0
author: Hermes Agent
license: LicenseRef-Local
metadata:
  hermes:
    tags: [hardware, fpga-high-speed]
    related_skills: [rtl-regression]
---
## When to Use
Use when debugging PCIe, DDR, Ethernet or FPGA DMA. P2 local review guide; execution requires board schematic, IP manuals and link counters.

## Workflow
Trace PHY, link, protocol and application separately. For PCIe inspect negotiated width/speed, completions and credits. For DDR check calibration and address pattern sensitivity. For Ethernet inspect PCS alignment, FEC and CRC. For DMA audit descriptor ownership, alignment, coherency and completion ordering.

## Verification
Compute payload bytes per measured second, not nominal line rate. Correlate counters at both ends with stalls, queue depth and errors. Compare small and large transfers and wrap boundaries. Use only authorized buffers and approved lab procedures; no device writes by default.

Keep proprietary files local. Review external code first. No deletion (including temporary files) without permission. Record evidence and separate proposed checks from executed results. Analysis here is offline; never present estimated throughput as measured.

Reference starting point: https://github.com/fpganinja/taxi

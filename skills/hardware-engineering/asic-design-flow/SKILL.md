---
name: asic-design-flow
description: Use when reviewing ASIC DFT, power intent or closure.
version: 0.1.0
author: Hermes Agent
license: LicenseRef-Local
metadata:
  hermes:
    tags: [hardware, asic-design-flow]
    related_skills: [rtl-regression]
---
## When to Use
Use when reviewing ASIC DFT, power intent or layout closure. P2 local review guide; execution requires approved PDK, libraries, modes, corners and reports.

## Workflow
Trace RTL through synthesis, scan insertion, floorplan, power grid, placement, CTS, route and extraction. Match Liberty, LEF, RC corners and SDC. Review UPF domains, legal states, isolation, level shifting and retention. Separate functional, scan shift and capture modes.

## Verification
Require equivalence checkpoints, scan connectivity and fault coverage with exclusions. Review congestion, skew, extracted setup/hold, IR/EM, DRC and LVS. Record tool and deck revisions. Open flow reports alone do not imply foundry signoff. Keep PDK data local.

Keep proprietary files local. Review external code first. No deletion (including temporary files) without permission. Record evidence and separate proposed checks from executed results. No implementation tools or PDK are installed here; review supplied reports only.

Reference starting point: https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts

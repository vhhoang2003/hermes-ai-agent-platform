---
name: vivado-engineering
description: Use when reviewing Vivado XDC, Tcl, routing or ILA.
version: 0.1.0
author: Hermes Agent
license: LicenseRef-Local
metadata:
  hermes:
    tags: [hardware, vivado-engineering]
    related_skills: [rtl-regression]
---
## When to Use
Use when reviewing Vivado XDC, Tcl, routing or ILA. P1 local review guide; execution requires Vivado, part, XDC and project checkpoint.

## Workflow
Record Vivado version, part and run stage. Inspect get_clocks and resolve XDC objects; check pin bank voltage and IO standards against board schematic. Review check_timing, report_clock_interaction, report_cdc and report_utilization before optimizing.

## Verification
On routed design inspect report_timing_summary -delay_type min_max, report_route_status and report_drc. Compare unconstrained paths and congestion. Clock ILA from a live synchronous domain, budget probe depth and RAM, recheck timing after insertion. Do not program hardware without approval.

Keep proprietary files local. Review external code first. No deletion (including temporary files) without permission. Record evidence and separate proposed checks from executed results. Vivado is not installed here; never present implementation or timing numbers that were not produced by a real run.

Reference starting point: https://docs.amd.com/

---
name: static-timing-analysis
description: Use when analyzing SDC, setup, hold or exceptions.
version: 0.1.0
author: Hermes Agent
license: LicenseRef-Local
metadata:
  hermes:
    tags: [hardware, static-timing-analysis]
    related_skills: [rtl-regression]
---
## When to Use
Use when analyzing SDC, setup, hold or timing exceptions. P1 local review guide; execution requires STA reports or netlist, Liberty, SDC and parasitics.

## Workflow
Inventory clocks and generated clocks, uncertainty, IO min/max delays, asynchronous groups and unconstrained endpoints. Identify corner, units, path group, launch/capture edges and exception precedence. Compute setup slack as required minus arrival; reverse for hold.

## Verification
Reconcile path arithmetic including skew and pessimism correction without double counting. Inspect WNS, TNS and violating endpoints per corner. Justify each false path functionally. Review paired hold semantics for multicycle setup. Positive slack with missing clocks is inconclusive.

Keep proprietary files local. Review external code first. No deletion (including temporary files) without permission. Record evidence and separate proposed checks from executed results. No STA engine is installed here; analyze supplied reports rather than claiming timing closure.

Reference starting point: https://github.com/The-OpenROAD-Project/OpenSTA

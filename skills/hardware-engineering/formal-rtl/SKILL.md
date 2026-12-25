---
name: formal-rtl
description: Use when reviewing SVA, proofs or RTL equivalence.
version: 0.1.0
author: Hermes Agent
license: LicenseRef-Local
metadata:
  hermes:
    tags: [hardware, formal-rtl]
    related_skills: [rtl-regression]
---
## When to Use
Use when reviewing SVA, proofs or RTL equivalence. P1 local review guide; execution requires formal frontend, solver and harness.

## Workflow
State clocks, initialization and reset assumptions. Assume only environment obligations. For ready/valid check valid && !ready |=> valid && $stable(data) under the specified reset disable condition. Guard history before using $past. Translate unsupported SVA to clocked assertions.

## Verification
Cover antecedents, stalls and reset exit. Inject a failing implementation to expose overconstraint. Separate bounded depth, induction, timeout and proof. For equivalence align latency, reset, memories and undefined values; report unmatched points and counterexample cycle.

Keep proprietary files local. Review external code first. No deletion (including temporary files) without permission. Record evidence and separate proposed checks from executed results. SymbiYosys is not installed here; never describe a proof as passing unless it ran.

Reference starting point: https://yosyshq.readthedocs.io/projects/sby/en/latest/

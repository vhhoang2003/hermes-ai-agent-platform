---
name: yosys-synthesis
description: Use when synthesizing RTL or reading Yosys statistics.
version: 0.1.0
author: Hermes Agent
license: LicenseRef-Local
metadata:
  hermes:
    tags: [hardware, yosys-synthesis]
    related_skills: [rtl-regression]
---
## When to Use
Use when synthesizing RTL or reading Yosys statistics. P1 local review guide; execution requires Yosys and target libraries.

## Workflow
Record top, defines, parameters, file order and supported SV subset. Review inputs first. In a fresh approved run adapt: read_verilog -sv design.sv; hierarchy -check -top top; proc; opt; check -assert; stat. Inspect latches and unresolved cells before mapping.

## Verification
For generic synthesis use synth -top top; check -assert; stat. Compare identical targets and settings. Verify inferred RAM ports, resets and DSP widths. Require equivalence or regression on mapped output. Generic cell count does not establish LUT utilization or timing.

Keep proprietary files local. Review external code first. No deletion (including temporary files) without permission. Record evidence and separate proposed checks from executed results. Yosys is not installed in this environment; do not report synthesis results that were not executed.

Reference starting point: https://yosyshq.readthedocs.io/projects/yosys/en/latest/

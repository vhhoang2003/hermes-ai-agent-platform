---
name: quartus-engineering
description: Use when reviewing Quartus QSF, TimeQuest or Signal Tap.
version: 0.1.0
author: Hermes Agent
license: LicenseRef-Local
metadata:
  hermes:
    tags: [hardware, quartus-engineering]
    related_skills: [rtl-regression]
---
## When to Use
Use when reviewing Quartus QSF, TimeQuest or Signal Tap. P1 local review guide; execution requires Quartus edition, device, revision, QSF and SDC.

## Workflow
Match revision, part, top, IP versions and pin assignments to board. Check SDC inclusion and clock derivation in Timing Analyzer. Inspect Report Clocks, unconstrained paths and exception reach before interpreting slack.

## Verification
Compare post-fit setup, hold, recovery and removal across corners. Separate ALMs, embedded memory and DSPs. For Signal Tap verify acquisition clock, trigger, sampling depth and matching programming image. Re-fit after debug changes; no board actions without approval.

Keep proprietary files local. Review external code first. No deletion (including temporary files) without permission. Record evidence and separate proposed checks from executed results. Quartus is not installed here; report only results from an actual compile.

Reference starting point: https://www.altera.com/

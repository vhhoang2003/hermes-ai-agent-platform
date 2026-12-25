# Skill Catalog

Skills are Markdown procedure files (`SKILL.md`) that Hermes loads on demand. Hermes bundles ~43 skills; the ones below are **custom** (not in the bundled manifest). Authorship note: skill front-matter says `author: Hermes Agent` because they were drafted by the agent under the owner's direction; see [engineering-contributions.md](engineering-contributions.md).

## Custom execution-layer skills (operational, exercised)
| Skill | Version | Purpose | Verification |
|---|---|---|---|
| [`chrome-browser-layer`](../skills/custom/chrome-browser-layer/SKILL.md) | 1.0.0 | Operating guide for the CDP tier + router + workflows; contains a dozen-plus tool-quirk pitfalls found by use | Backed by router tests 31/31 and live use |
| [`desktop-execution-layer`](../skills/custom/desktop-execution-layer/SKILL.md) | 1.0.0 | Rules for the guarded desktop tier | Backed by gateway audit log; owner's benchmark: idle 4.1 MB, peak 22.6 MB, health calls 71-114 ms (not reproduced here) |

## Hardware-engineering skills (13)
All are ~1.3-1.9 KB, version 0.1.x, `license: LicenseRef-Local` (**no OSS license until the owner chooses one - see third-party-attribution.md**). Each states what it cannot claim.
Only `rtl-regression` has an executed artifact (the [`hardware-lab`](../hardware-lab/)). The other 12 were **structure-validated only** (front-matter parse, name match, description length, sections present); required EDA tools are not installed on the author's machine.

| Skill | Domain | Inputs -> outputs | Needs | Status |
|---|---|---|---|---|
| `rtl-regression` | RTL verification | FIFO/stream RTL -> scoreboard review, regression checklist | Verilator 5.020 (WSL) | Lint re-run clean (Verilator 5.020) and Python CDC fixtures re-run passing for this release; 4 seeded simulations are recorded in `hardware-lab/baseline-results.txt` from the owner's original build (not re-run here) |
| `cdc-rdc-analysis` | CDC/RDC | async FIFO design -> review checklist (Gray pointers, synchronizers, resets) | none for review | Review guide; digital model only, no CDC tool |
| `cocotb-verification` | Testbench | scoreboards/coverage -> review | cocotb 1.9.2 | Structure only; `test_stream.py` written, **not run** |
| `axi-verification` | Protocols | AXI4/Lite/Stream traces -> protocol-check list | simulator or trace | Structure only |
| `formal-rtl` | Formal | SVA/proofs -> review | SymbiYosys (absent) | Structure only |
| `static-timing-analysis` | STA | SDC + reports -> slack triage | OpenSTA/vendor (absent) | Structure only |
| `yosys-synthesis` | Synthesis | RTL -> stat reading | Yosys (absent) | Structure only |
| `vivado-engineering` | FPGA (AMD) | XDC/Tcl -> review | Vivado (absent) | Structure only |
| `quartus-engineering` | FPGA (Intel) | QSF/SDC -> review | Quartus (absent) | Structure only |
| `uvm-verification` | UVM | agents/sequences -> review | UVM simulator (absent) | Structure only |
| `fpga-high-speed` | FPGA debug | PCIe/DDR/Ethernet issues -> debug plan | board (none) | Structure only |
| `asic-design-flow` | ASIC | DFT/power intent -> closure review | PDK + tools (absent) | Structure only |
| `hardware-in-loop` | Test planning | FPGA board tests -> plan | board + instruments (none) | Structure only |

### Representative synthetic example (from the skill's own fixtures)
Given a depth-8 asynchronous FIFO, `cdc-rdc-analysis` directs the agent to use N+1-bit registered Gray pointers and compare next-local-Gray against the synchronized remote Gray with the top two bits inverted for *full*. `hardware-lab/bench/check.py` models exactly this and asserts, for 3 clock-ratio pairs, that no data is lost or duplicated (`model 3 7 487`, `model 11 4 340`, `model 5 5 659` words) - a **digital model, not metastability or signoff**.

## Not custom (not published here)
Bundled Hermes skills, `computer-use` (credited to its upstream author), and `self-evolution` (wraps the upstream NousResearch tool). See [third-party-attribution.md](third-party-attribution.md).

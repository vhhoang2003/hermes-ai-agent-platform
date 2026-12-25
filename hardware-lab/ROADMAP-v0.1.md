# Hardware development roadmap status | 2026-12-19

All 12 planned skills are authored (v0.1.0), saved under `skills/`, and registered with Hermes
in category `hardware-engineering` (13 total including rtl-regression v0.1.1).

Validation actually performed: YAML frontmatter parse, name match, description <= 60 chars,
required sections present, registered copy byte-identical to this workspace copy. 12/12 passed.

NOT performed: synthesis, STA, formal proof, UVM, Vivado/Quartus compile, board bring-up.
Those tools are absent from this machine. Each affected SKILL.md states this explicitly so the
skill cannot be used to report results that were never produced.

| Priority | Skill | Hermes | Validation | Execution dependency |
|---|---|---|---|---|
| P0 | [cocotb-verification](../skills/hardware-engineering/cocotb-verification/SKILL.md) | registered, available | structure validated; no tool run | cocotb 1.9.2 + Verilator 5.020 (present in WSL) |
| P0 | [cdc-rdc-analysis](../skills/hardware-engineering/cdc-rdc-analysis/SKILL.md) | registered, available | structure validated; no tool run | no tool needed for review; CDC engine absent |
| P0 | [axi-verification](../skills/hardware-engineering/axi-verification/SKILL.md) | registered, available | structure validated; no tool run | simulator or trace; Verilator present |
| P1 | [yosys-synthesis](../skills/hardware-engineering/yosys-synthesis/SKILL.md) | registered, available | structure validated; no tool run | Yosys (NOT installed) |
| P1 | [formal-rtl](../skills/hardware-engineering/formal-rtl/SKILL.md) | registered, available | structure validated; no tool run | SymbiYosys/solver (NOT installed) |
| P1 | [static-timing-analysis](../skills/hardware-engineering/static-timing-analysis/SKILL.md) | registered, available | structure validated; no tool run | OpenSTA or vendor STA (NOT installed) |
| P1 | [vivado-engineering](../skills/hardware-engineering/vivado-engineering/SKILL.md) | registered, available | structure validated; no tool run | Vivado (NOT installed) |
| P1 | [quartus-engineering](../skills/hardware-engineering/quartus-engineering/SKILL.md) | registered, available | structure validated; no tool run | Quartus (NOT installed) |
| P2 | [uvm-verification](../skills/hardware-engineering/uvm-verification/SKILL.md) | registered, available | structure validated; no tool run | UVM-capable simulator (NOT installed) |
| P2 | [fpga-high-speed](../skills/hardware-engineering/fpga-high-speed/SKILL.md) | registered, available | structure validated; no tool run | board + counters (none attached) |
| P2 | [asic-design-flow](../skills/hardware-engineering/asic-design-flow/SKILL.md) | registered, available | structure validated; no tool run | PDK + implementation tools (NOT installed) |
| P2 | [hardware-in-loop](../skills/hardware-engineering/hardware-in-loop/SKILL.md) | registered, available | structure validated; no tool run | FPGA board + instruments (none attached) |

Previous versions are preserved under `history/`. Nothing is deleted without user approval.

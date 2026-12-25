> **Public-release notes (added during audit; the original text below is otherwise unchanged)**
> 1. The original text says the FIFO has a "synchronous active high flush". `rtl/stream_fifo.sv` has **no flush port**; the testbench's cycle-500 event is a synchronous **reset** that discards queued data. Read "flush" below as "reset".
> 2. The module is a **4-entry, 8-bit** FIFO (the roadmap calls it "4x8"); the original text's "depth-8" wording refers to the separate CDC *model* in `bench/check.py`, not the RTL.
> 3. Replaying the full baseline needs a Verilator build (`sim1/`), which is **not included** (build output). Without it only `fixtures()` in `bench/check.py` and the lint command can be run. `baseline-results.txt` is the owner's recorded output.
> 4. Build/replay commands assume WSL Ubuntu with Verilator 5.020 and use paths relative to this folder.

# Hardware lab | 2026-12-19 | v0.1
Local Hermes skill rtl-regression: initial workflow for 4x8 stream FIFO, not a general IP certification. Windows host, Ubuntu WSL, Python 3.12. No native Windows validation. No external RTL or scripts integrated. Monthly review notes go in reviews/. Record changed versions, regressions and decisions there.

## Run from here
```
wsl -d Ubuntu --exec verilator --lint-only -Wall rtl/stream_fifo.sv
wsl -d Ubuntu --exec python3 -B bench/check.py
```
Verilator 5.020 lint clean. Original build: `verilator --binary -j 3 --timing --top-module tb --Mdir sim1 bench/tb.sv rtl/stream_fifo.sv` with make/g++. Do not rebuild without permission for automatic temporary deletion; always use a fresh output directory. SHA256 manifest binds replay to initial inputs/executable (drift detection, not authentication). See results/baseline.txt. Review code before replay. No production inputs.

## Digital IC and verification
rtl/stream_fifo.sv uses extra wrap bit, asynchronous read, synchronous active high flush, no push at full even on a pop. push is source VALID; pop is sink READY. No sidebands. This is a minimal AXI-Stream-like data channel, not AXI memory mapped or a compliance test. bench/tb.sv compares before NBA updates, checks stalled head and flags, drains after randomized traffic. Cycle 500 discards queued data, explaining send/receive differences. Two-state simulation cannot establish X safety. bench/test_stream.py targets cocotb 1.9.2, not yet simulated; needs VPI build and ns-compatible precision.

## CDC and FPGA
bench/check.py models depth-8 binary pointers crossing as registered Gray with two destination stages. Full at equal low binary address and opposite wrap translates to flipping both high Gray bits. Check source single-bit changes, not successive destination samples which may skip. Reset shift fixture checks synchronous release sequence only. For hardware constrain bus skew, preserve synchronizers, review reset reconvergence and independent resets; no metastability model. Synthetic slack checks use required minus arrival for setup and reverse for hold. Synthetic area comparison trades FF/LUT for RAM; a synchronous block RAM needs read latency handling and a stall-safe output stage. No synthesis, timing, placement, formal or hardware run.

## Inventory | reviewed 2026-12-19
Reference-only sources need a text reader on Windows/Linux, not runtime dependencies. Hashes are observed HEADs, not attestations. No upstream tests run. Recheck licenses before any reuse.
- lowRISC/style-guides 854db0be5f7b0b97d2da7ba03d7e3b5ef541cda8: selected RTL style reference, separate sequential and combinational logic; not a lint ruleset. License of prose not verified.[1]
- alexforencich/verilog-axi 516bd5dadc3365b7f9e225d2af8fe0b8d804fe53: rejected for new adoption; superseded.[2]
- fpganinja/taxi cc70b270b910d369ab1ad7b3855e76399fd461f1: Aug 2026 push; study only, CERN-OHL-S-2.0. Gray comparator methodology, not frame mode or code reuse.[3]
- ZipCPU/wb2axip 2e8d3bc2d26ddc33d1881022a2a2b9d3f0c16b9b: Sep 2026 push; skidbuffer file Apache-2.0, stall stability contract; no repository-wide license assumption.[5]
- EDA: https://github.com/verilator/verilator 5.020 existing WSL CLI used; https://github.com/cocotb/cocotb 1.9.2 existing Python library. No upgrades. Verible v0.0-4318-g18044dc8 deferred until a style gate is specified. No third-party skill/MCP required.

## Queue
1. VPI cross-check, deliberate fault detection. 2. Dual-clock RTL with reset contracts and formal safety. 3. Yosys mapping and target-specific timing with actual part, clock and constraints. 4. Review Cummings SNUG 2002 asynchronous FIFO paper and vendor CDC guides before physical signoff work.

## Sources

[1] https://raw.githubusercontent.com/lowRISC/style-guides/854db0be5f7b0b97d2da7ba03d7e3b5ef541cda8/VerilogCodingStyle.md
[2] https://raw.githubusercontent.com/alexforencich/verilog-axi/master/README.md
[3] https://raw.githubusercontent.com/fpganinja/taxi/master/src/axis/rtl/taxi_axis_async_fifo.sv
[5] https://raw.githubusercontent.com/ZipCPU/wb2axip/master/rtl/skidbuffer.v
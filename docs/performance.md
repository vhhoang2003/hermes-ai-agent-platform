# Performance

All figures are from `scripts/benchmark.py` (raw output: [`benchmark-results.json`](benchmark-results.json)) on Windows 11, 12 logical CPUs, Python 3.13.5, run once for this release. Single run, single machine, no warm-up control: treat as order-of-magnitude.

| Metric | n | p50 | p95 | Notes |
|---|---|---|---|---|
| Router `plan()` in-process | 6,200 | 23.6 us | 48.0 us | 31 task strings x 200 |
| Router CLI incl. interpreter start-up | 30 | 83.4 ms | 97.5 ms | dominated by Python start-up |
| Gateway allowed call overhead (null backend, audit on) | 6,000 | 666 us | 924 us | mostly one file append |
| Gateway unauthorized call | 1,800 | 711 us | 1.0 ms | **1,800 / 1,800 rejected** |
| Watchdog kill of a synthetic 30 s sleeper (1.0 s timer) | 5 | mean 1.008 s | max 1.011 s | kill accuracy, not a live gateway call |

## Observed, from real logs (not controlled)
- OmniRoute upstream calls: p50 ~4.5 s, p95 ~24 s, 594 successes of 638 (n=638, one week) - see [llm-orchestration.md](llm-orchestration.md).
- Browser layer memory at one read-only snapshot with the CDP server idle: ~43 MB RSS (private ~66 MB) for the node MCP process; OmniRoute's two node processes were ~455 MB RSS and are **not** attributed to this project. Owner-recorded earlier figures: automation Chrome ~130 MB idle (837 MB before idle kill), guarded desktop tier idle 4.1 MB / peak 22.6 MB.

## Not benchmarked
End-to-end agent task latency, live desktop snapshot latency, workflow completion rate, CPU under sustained load, memory-retrieval latency, failure-recovery time, cost per task.

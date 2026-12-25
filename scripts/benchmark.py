#!/usr/bin/env python3
"""Reproducible micro-benchmarks for the router and gateway. Synthetic inputs, no network, no desktop access.

  python scripts/benchmark.py [--out results.json]

Measures: router plan() latency (in-process), router CLI latency (process spawn),
gateway authorization overhead (in-process), unauthorized-call rejection rate,
and watchdog kill timing against a synthetic sleeping subprocess.
"""
import argparse, importlib.util, json, os, platform, statistics, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "desktop-gateway"))
from desktop_gateway.server import Audit, Lease, handle_call, GENERIC_ERROR  # noqa: E402
from desktop_gateway.policy import PUBLIC_TOOLS  # noqa: E402

spec = importlib.util.spec_from_file_location("router", ROOT / "src/browser-router/bridges/router.py")
router = importlib.util.module_from_spec(spec); spec.loader.exec_module(router)
sys.path.insert(0, str(ROOT / "src/browser-router/tests"))
CASES = [c[0] for c in __import__("test_router").CASES]

def pct(xs, p): xs = sorted(xs); return xs[min(len(xs) - 1, int(len(xs) * p))]
def stats_us(xs): return {"n": len(xs), "p50_us": round(statistics.median(xs) * 1e6, 1),
                          "p95_us": round(pct(xs, .95) * 1e6, 1), "max_us": round(max(xs) * 1e6, 1)}

class Null:
    def execute(self, *a): return {}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out"); a = ap.parse_args()
    res = {"env": {"python": platform.python_version(), "os": platform.platform(), "cpu_count": os.cpu_count()}}

    # 1. router decision latency, in-process
    xs = []
    for _ in range(200):
        for t in CASES:
            t0 = time.perf_counter(); router.plan(t); xs.append(time.perf_counter() - t0)
    res["router_plan_inprocess"] = stats_us(xs)

    # 2. router CLI latency (includes interpreter start-up)
    ys = []
    for t in CASES[:10] * 3:
        t0 = time.perf_counter()
        subprocess.run([sys.executable, str(ROOT / "src/browser-router/bridges/router.py"), "plan", "--json", t],
                       capture_output=True, check=True)
        ys.append(time.perf_counter() - t0)
    res["router_cli_spawn"] = {"n": len(ys), "p50_ms": round(statistics.median(ys) * 1e3, 1), "p95_ms": round(pct(ys, .95) * 1e3, 1)}

    # 3. gateway authorization overhead (null backend; audit to a temp file like production)
    with tempfile.TemporaryDirectory() as d:
        audit, lease, calls = Audit(Path(d) / "a.jsonl"), Lease(), []
        reqs = [(n, {}) for n in ("desktop_status", "desktop_version")] + [("desktop_snapshot", {"window_id": "w-1"})]
        for _ in range(2000):
            for n, args in reqs:
                t0 = time.perf_counter(); handle_call(n, args, Null(), audit, lease); calls.append(time.perf_counter() - t0)
        res["gateway_allowed_call_overhead_with_audit"] = stats_us(calls)
        # 4. unauthorized rejection
        bad = ["desktop_click", "desktop_type", "desktop_clipboard_get", "desktop_launch", "desktop_sandbox_exec",
               "desktop_batch", "x", "", None] * 200
        rej, ts = 0, []
        for n in bad:
            t0 = time.perf_counter(); r = handle_call(n, {}, Null(), audit, lease); ts.append(time.perf_counter() - t0)
            rej += (r == {"ok": False, "error": GENERIC_ERROR})
        res["gateway_unauthorized"] = {"attempts": len(bad), "rejected": rej, **stats_us(ts)}

    # 5. watchdog: kill a synthetic 30 s sleeper after 1.0 s
    import threading
    kills = []
    for _ in range(5):
        p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        t0 = time.perf_counter(); tm = threading.Timer(1.0, p.kill); tm.start(); p.wait(); tm.cancel()
        kills.append(time.perf_counter() - t0)
    res["watchdog_kill_1s"] = {"n": 5, "mean_s": round(statistics.mean(kills), 3), "max_s": round(max(kills), 3)}
    res["not_benchmarked"] = ["end-to-end agent latency", "live desktop snapshot", "LLM routing latency (see docs/performance.md for observed gateway logs)",
                              "task completion rate", "CPU under load"]
    print(json.dumps(res, indent=2))
    if a.out: Path(a.out).write_text(json.dumps(res, indent=2))

if __name__ == "__main__": main()

#!/usr/bin/env python3
"""Demo 1: ask the router to plan synthetic tasks. No browser, no network."""
import importlib.util, pathlib
p = pathlib.Path(__file__).resolve().parents[1] / "src/browser-router/bridges/router.py"
s = importlib.util.spec_from_file_location("router", p); r = importlib.util.module_from_spec(s); s.loader.exec_module(r)
TASKS = ["extract the pricing table from a JS-heavy page", "block images while scraping 50 product pages",
         "read the value in the address bar", "describe the canvas visualisation",
         "summarize my gmail inbox", "submit the purchase order form",
         "export the session cookies from chrome", "read the clipboard contents"]
for t in TASKS:
    x = r.plan(t)
    if x["blocked"]:
        print(f"{t!r:55} -> BLOCKED ({x['reason'].split(':')[0]})")
    else:
        print(f"{t!r:55} -> {x['tier']:7} confirm={x['requires_confirmation']!s:5} ladder={'>'.join(x['fallback_order'])}")

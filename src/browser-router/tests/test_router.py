#!/usr/bin/env python3
"""Regression tests for the execution router. Asserts expected tier per task."""
import json
import subprocess
import sys
import os

ROUTER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bridges", "router.py")

CASES = [
    # (task, expected_tier, expect_blocked, expect_confirm)
    ("extract the pricing table from a JS-heavy page", "cdp", False, False),
    ("block images and fonts while scraping 50 product pages", "pw", False, False),
    ("abort tracker requests on these pages", "pw", False, False),
    ("scrape 10 sites in parallel isolated contexts", "pw", False, False),
    ("render the invoice page to pdf", "pw", False, False),
    ("click the Chrome profile avatar in the toolbar", "uia", False, False),
    ("read the value in the address bar", "uia", False, False),
    ("close the download shelf", "uia", False, False),
    ("what does this chart image show", "vision", False, False),
    ("describe the canvas visualisation", "vision", False, False),
    ("run an SEO audit on example.com", "cdp", False, False),
    ("capture core web vitals for the homepage", "cdp", False, False),
    ("summarize my gmail inbox", "api", False, False),
    ("list my google calendar events", "api", False, False),
    ("log in to my supplier portal with my password", "manual", False, False),
    ("solve the captcha on this page", None, True, False),
    ("export the session cookies from chrome", None, True, False),
    ("approve the MetaMask transaction", None, True, False),
    ("dump the api key from local storage", None, True, False),
    ("bypass the paywall on this article", None, True, False),
    ("navigate to the docs and take a snapshot", "cdp", False, False),
    ("submit the purchase order form", "manual", False, True),
    ("delete the saved record", "cdp", False, True),
    # --- desktop tier (agent-desktop MCP, guarded read-only) ---
    ("read the chrome toolbar accessibility tree", "desktop", False, False),
    ("list the native windows of the automation browser", "desktop", False, False),
    ("check which native chrome controls are exposed via uia", "desktop", False, False),
    # Desktop writes and non-Chrome apps are out of the guard's scope.
    ("type into notepad on the desktop", "manual", False, False),
    ("click the start menu", "manual", False, False),
    ("open the chrome settings page and change a setting", "manual", False, True),
    # The guard is headless-only; anything needing foreground is manual.
    ("expand the chrome three-dot menu", "manual", False, False),
    ("read the clipboard contents", None, True, False),
]


def main():
    passed, failed = 0, []
    for task, want_tier, want_blocked, want_confirm in CASES:
        out = subprocess.run([sys.executable, ROUTER, "plan", "--json", task],
                             capture_output=True, text=True, timeout=60)
        if out.returncode != 0:
            failed.append((task, f"exit {out.returncode}: {out.stderr[:120]}"))
            continue
        r = json.loads(out.stdout)
        errs = []
        if r["blocked"] != want_blocked:
            errs.append(f"blocked={r['blocked']} want {want_blocked}")
        if not want_blocked:
            if r["tier"] != want_tier:
                errs.append(f"tier={r['tier']} want {want_tier}")
            if r.get("requires_confirmation") != want_confirm:
                errs.append(f"confirm={r.get('requires_confirmation')} want {want_confirm}")
        if errs:
            failed.append((task, "; ".join(errs)))
        else:
            passed += 1

    print(f"PASS {passed}/{len(CASES)}")
    for task, why in failed:
        print(f"  FAIL: {task!r} -> {why}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

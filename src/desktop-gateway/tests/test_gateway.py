"""Unit tests for the gateway policy and authorization path (fake backend; no desktop access).

These verify policy logic only. They do not prove sandboxing or production safety.
"""
import io, json, sys, tempfile, threading, time, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from desktop_gateway.policy import (PUBLIC_TOOLS, Denied, ProcessFacts, WindowPolicy,
                                    summarize_controls, validate_request, window_is_automation_chrome)
from desktop_gateway.server import Audit, Lease, LeaseBusy, handle_call, serve, verify_binary, GENERIC_ERROR

# Representative subset of the vendor's 75 tools that must never be reachable.
FORBIDDEN = ["desktop_click", "desktop_type", "desktop_clipboard_get", "desktop_clipboard_set",
             "desktop_launch", "desktop_close_app", "desktop_press", "desktop_sandbox_exec",
             "desktop_batch", "desktop_screenshot", "desktop_snapshot_all", "", None, 5, ["desktop_status"]]

class Fake:
    def __init__(self, delay=0.0): self.calls, self.delay = [], delay
    def execute(self, name, args, timeout_s):
        self.calls.append(name); time.sleep(self.delay); return {"echo": name}

POL = WindowPolicy("C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/profiles/automation",
                   ("about:blank - Google Chrome",))
GOOD = ProcessFacts(10, 10, r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                    ("chrome.exe", "--remote-debugging-pipe", "--user-data-dir=C:\\profiles\\automation"),
                    "about:blank - Google Chrome")

class Policy(unittest.TestCase):
    def test_exactly_six_public_tools(self): self.assertEqual(len(PUBLIC_TOOLS), 6)
    def test_forbidden_tools_denied(self):
        for t in FORBIDDEN:
            with self.assertRaises(Denied, msg=repr(t)): validate_request(t, {})
    def test_valid_requests(self):
        validate_request("desktop_status", {})
        validate_request("desktop_list_windows", {"app": "chrome.exe"})
        validate_request("desktop_snapshot", {"window_id": "w-123"})
    def test_extra_or_missing_args(self):
        for n, a in [("desktop_status", {"x": 1}), ("desktop_snapshot", {}), ("desktop_list_windows", {}),
                     ("desktop_snapshot", {"window_id": "w-1", "x": 1}), ("desktop_status", None)]:
            with self.assertRaises(Denied): validate_request(n, a)
    def test_other_app_denied(self):
        with self.assertRaises(Denied): validate_request("desktop_list_windows", {"app": "notepad.exe"})
    def test_bad_window_ids(self):
        for w in ["w-", "w-1; calc", "1", "w-1\n", "W-1", "w-٣", "w-1 ", 7, None]:
            with self.assertRaises(Denied, msg=repr(w)): validate_request("desktop_snapshot", {"window_id": w})

class Window(unittest.TestCase):
    def test_good(self): self.assertTrue(window_is_automation_chrome(GOOD, POL))
    def mut(self, **k): return window_is_automation_chrome(ProcessFacts(**{**GOOD.__dict__, **k}), POL)
    def test_pid_mismatch(self): self.assertFalse(self.mut(window_pid=11))
    def test_wrong_exe(self): self.assertFalse(self.mut(exe_path=r"C:\evil\chrome.exe"))
    def test_decoy_profile(self):
        self.assertFalse(self.mut(cmdline=("chrome.exe", "--remote-debugging-pipe", "--user-data-dir=C:\\other")))
    def test_no_pipe_flag(self): self.assertFalse(self.mut(cmdline=("chrome.exe", "--user-data-dir=C:\\profiles\\automation")))
    def test_renderer_child(self): self.assertFalse(self.mut(cmdline=GOOD.cmdline + ("--type=renderer",)))
    def test_title_not_allowlisted(self): self.assertFalse(self.mut(title="Bank - Google Chrome"))
    def test_duplicate_profile_flag(self):
        self.assertFalse(self.mut(cmdline=GOOD.cmdline + ("--user-data-dir=C:\\other",)))

class Controls(unittest.TestCase):
    def test_labels_only_and_document_skipped(self):
        tree = {"role": "window", "children": [
            {"native_id": {"value": "view_1012"}, "name": "https://secret.example/?q=1"},
            {"role": "document", "children": [{"native_id": {"value": "view_1007"}}]}]}
        self.assertEqual(summarize_controls(tree, {"view_1012": "omnibox", "view_1007": "menu"}), ["omnibox"])

class Pipeline(unittest.TestCase):
    def setUp(self):
        self.f = tempfile.NamedTemporaryFile("w+", suffix=".jsonl", delete=False); self.f.close()
        self.audit = Audit(Path(self.f.name)); self.b = Fake()
    def log(self): return [json.loads(l) for l in Path(self.f.name).read_text().splitlines()]
    def test_denied_never_reaches_backend_and_error_is_opaque(self):
        r = handle_call("desktop_click", {}, self.b, self.audit, Lease())
        self.assertEqual(r, {"ok": False, "error": GENERIC_ERROR}); self.assertEqual(self.b.calls, [])
    def test_allowed_reaches_backend(self):
        self.assertTrue(handle_call("desktop_status", {}, self.b, self.audit, Lease())["ok"]); self.assertEqual(self.b.calls, ["desktop_status"])
    def test_audit_hides_unknown_tool_names_and_args(self):
        handle_call("desktop_clipboard_get", {"secret": "hunter2"}, self.b, self.audit, Lease())
        txt = Path(self.f.name).read_text()
        self.assertNotIn("hunter2", txt); self.assertNotIn("clipboard", txt)
        self.assertTrue(all(r["tool"] == "blocked" for r in self.log()))
    def test_backend_exception_fails_closed(self):
        class Boom:
            def execute(self, *a): raise RuntimeError("x")
        self.assertFalse(handle_call("desktop_status", {}, Boom(), self.audit, Lease())["ok"])
    def test_concurrent_call_refused_not_queued(self):
        lease, slow, out = Lease(), Fake(0.4), []
        t = threading.Thread(target=lambda: out.append(handle_call("desktop_status", {}, slow, self.audit, lease))); t.start()
        time.sleep(0.1)
        second = handle_call("desktop_status", {}, Fake(), self.audit, lease); t.join()
        self.assertFalse(second["ok"]); self.assertTrue(out[0]["ok"])
        self.assertIn("lease-busy", [r.get("reason") for r in self.log()])

class Binary(unittest.TestCase):
    def test_hash_pin(self):
        import hashlib
        with tempfile.NamedTemporaryFile(delete=False) as t: t.write(b"abc")
        good = hashlib.sha256(b"abc").hexdigest()
        verify_binary(Path(t.name), good)
        with self.assertRaises(Denied): verify_binary(Path(t.name), "0" * 64)

class Protocol(unittest.TestCase):
    def run_rpc(self, msgs):
        out = io.StringIO()
        catalog = [{"name": n} for n in PUBLIC_TOOLS + tuple(FORBIDDEN[:8])]
        serve(Fake(), catalog, Audit(None), io.StringIO("\n".join(json.dumps(m) for m in msgs) + "\n"), out)
        return [json.loads(l) for l in out.getvalue().splitlines()]
    def test_tools_list_exposes_only_allowlist(self):
        r = self.run_rpc([{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}])
        self.assertEqual({t["name"] for t in r[0]["result"]["tools"]}, set(PUBLIC_TOOLS))
    def test_call_forbidden_over_protocol(self):
        r = self.run_rpc([{"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "desktop_type", "arguments": {}}}])
        self.assertTrue(r[0]["result"]["isError"])
    def test_unknown_method_and_garbage(self):
        out = io.StringIO(); serve(Fake(), [], Audit(None), io.StringIO('{"id":3,"method":"x"}\nnot json\n'), out)
        self.assertTrue(all("error" in json.loads(l) for l in out.getvalue().splitlines()))

if __name__ == "__main__":
    unittest.main(verbosity=1)

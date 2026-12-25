#!/usr/bin/env python3
"""Demo 2: drive the gateway over MCP JSON-RPC with a fake backend; show default-deny in action."""
import io, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src/desktop-gateway"))
from desktop_gateway.server import Audit, serve
from desktop_gateway.policy import PUBLIC_TOOLS

class Fake:
    def execute(self, name, args, timeout_s): return {"fake": name}

catalog = [{"name": n} for n in PUBLIC_TOOLS + ("desktop_click", "desktop_type", "desktop_clipboard_get")]
calls = [("desktop_status", {}), ("desktop_snapshot", {"window_id": "w-42"}), ("desktop_click", {"ref": "@e1"}),
         ("desktop_clipboard_get", {}), ("desktop_list_windows", {"app": "notepad.exe"}), ("desktop_snapshot", {"window_id": "w-1; calc"})]
msgs = [{"jsonrpc": "2.0", "id": 0, "method": "tools/list"}] + [
    {"jsonrpc": "2.0", "id": i + 1, "method": "tools/call", "params": {"name": n, "arguments": a}} for i, (n, a) in enumerate(calls)]
out = io.StringIO(); serve(Fake(), catalog, Audit(None), io.StringIO("\n".join(map(json.dumps, msgs)) + "\n"), out)
rep = [json.loads(l) for l in out.getvalue().splitlines()]
print("tools/list exposes:", [t["name"] for t in rep[0]["result"]["tools"]], f"({len(rep[0]['result']['tools'])} of {len(catalog)} in catalog)")
for (n, a), r in zip(calls, rep[1:]):
    print(f"{n:24} {json.dumps(a):28} -> {'ALLOWED' if not r['result']['isError'] else 'DENIED '}  {json.loads(r['result']['content'][0]['text'])}")

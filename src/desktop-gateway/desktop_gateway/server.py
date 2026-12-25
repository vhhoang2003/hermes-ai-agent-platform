"""MCP (JSON-RPC over stdio) server that mediates every call through policy.

Backends are injected so the authorization path can be tested with a fake.
The deployed single-file ``guard.py`` is the production original; this module
is a readable, parameterized refactor of the same design (see docs).
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Callable, Protocol

from .policy import (PUBLIC_TOOLS, Denied, WindowPolicy, validate_request)

GENERIC_ERROR = "Restricted, busy, or unverifiable target; stop."
DEFAULT_TIMEOUT_S = 38.0


class Backend(Protocol):
    """Anything that can execute an already-authorized call."""
    def execute(self, name: str, args: dict, timeout_s: float) -> object: ...


class Audit:
    """Append-only JSONL. Records tool name + status only (never arguments)."""
    def __init__(self, path: Path | None):
        self.path = path

    def write(self, tool: str, status: str, reason: str | None = None) -> None:
        if self.path is None:
            return
        rec = {"ts": time.time(), "tool": tool if tool in PUBLIC_TOOLS else "blocked", "status": status}
        if reason:
            rec["reason"] = reason
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")


class LeaseBusy(Denied):
    pass


class Lease:
    """Non-blocking single-holder lock: a second concurrent call is refused, not queued."""
    def __init__(self):
        self._lock = threading.Lock()

    def __enter__(self):
        if not self._lock.acquire(blocking=False):
            raise LeaseBusy("lease-busy")
        return self

    def __exit__(self, *exc):
        self._lock.release()


def verify_binary(path: Path, expected_sha256: str) -> None:
    """Hash-pin the vendor binary immediately before launch (TOCTOU window remains)."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected_sha256.lower():
        raise Denied("binary-hash-mismatch")


class SubprocessBackend:
    """Runs one vendor CLI call with a hard kill timer. Not unit-tested live."""
    def __init__(self, argv_builder: Callable[[str, dict], list[str]], exe: Path, exe_sha256: str):
        self.argv_builder, self.exe, self.sha = argv_builder, exe, exe_sha256

    def execute(self, name: str, args: dict, timeout_s: float):
        verify_binary(self.exe, self.sha)
        proc = subprocess.Popen(self.argv_builder(name, args), stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL)
        timer = threading.Timer(timeout_s, proc.kill)
        timer.start()
        try:
            out, _ = proc.communicate()
            if proc.returncode != 0:
                raise Denied("backend-failed")
            return json.loads(out)
        finally:
            timer.cancel()
            if proc.poll() is None:
                proc.kill()


def handle_call(name, args, backend: Backend, audit: Audit, lease: Lease,
                timeout_s: float = DEFAULT_TIMEOUT_S) -> dict:
    """Authorize -> lease -> execute -> audit. Every failure becomes one opaque error."""
    audit.write(name if isinstance(name, str) else "?", "requested")
    try:
        validate_request(name, args)
        with lease:
            data = backend.execute(name, args, timeout_s)
        audit.write(name, "ok")
        return {"ok": True, "data": data}
    except Exception as exc:  # fail closed: any error, including bugs, is a denial
        reason = str(exc) if isinstance(exc, Denied) else "internal-error"
        audit.write(name if isinstance(name, str) else "?", "denied-or-failed", reason)
        return {"ok": False, "error": GENERIC_ERROR}


def serve(backend: Backend, catalog: list[dict], audit: Audit, stdin=None, stdout=None) -> None:
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    lease = Lease()
    public = [t for t in catalog if t["name"] in PUBLIC_TOOLS]
    for line in stdin:
        try:
            q = json.loads(line)
            mid, method = q.get("id"), q["method"]
            if mid is None:
                continue  # notification
            if method == "initialize":
                result = {"protocolVersion": "2025-03-26", "capabilities": {"tools": {}},
                          "serverInfo": {"name": "desktop-gateway", "version": "1.0"}}
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": public}
            elif method == "tools/call":
                p = q["params"]
                body = handle_call(p.get("name"), p.get("arguments", {}), backend, audit, lease)
                result = {"content": [{"type": "text", "text": json.dumps(body)}],
                          "isError": not body["ok"]}
            else:
                raise Denied("unknown-method")
            reply = {"jsonrpc": "2.0", "id": mid, "result": result}
        except Exception:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Denied"}}
        stdout.write(json.dumps(reply) + "\n")
        stdout.flush()

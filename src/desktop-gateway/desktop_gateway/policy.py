"""Pure policy functions: no I/O, no subprocesses, fully unit-testable.

Everything the gateway decides about *whether* a call may proceed lives here.
Anything not explicitly allowed is denied (default-deny).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import PureWindowsPath

# The only tools ever exposed. Everything else in the vendor catalog (75 tools
# in agent-desktop 1.4.1: click, type, clipboard, launch, sandbox, ...) is denied.
PUBLIC_TOOLS = (
    "desktop_version",
    "desktop_status",
    "desktop_permissions",
    "desktop_list_displays",
    "desktop_list_windows",
    "desktop_snapshot",
)

# Exact argument keys each tool must receive (no more, no fewer).
REQUIRED_ARGS = {
    "desktop_version": (),
    "desktop_status": (),
    "desktop_permissions": (),
    "desktop_list_displays": (),
    "desktop_list_windows": ("app",),
    "desktop_snapshot": ("window_id",),
}

ALLOWED_APP = "chrome.exe"
# ASCII digits only; fullmatch (not "$") so a trailing newline cannot slip through.
_WINDOW_ID = re.compile(r"w-[0-9]+")


class Denied(Exception):
    """Raised for every policy rejection. The reason is logged, never returned."""


def validate_request(name: object, args: object) -> None:
    """Reject anything that is not an allowlisted tool with exactly its schema."""
    if not isinstance(name, str) or name not in PUBLIC_TOOLS:
        raise Denied("tool-not-allowlisted")
    if not isinstance(args, dict):
        raise Denied("arguments-not-object")
    if set(args) != set(REQUIRED_ARGS[name]):
        raise Denied("argument-keys-mismatch")
    if "app" in args and args["app"] != ALLOWED_APP:
        raise Denied("app-not-allowed")
    if "window_id" in args:
        wid = args["window_id"]
        if not isinstance(wid, str) or not _WINDOW_ID.fullmatch(wid):
            raise Denied("bad-window-id")


@dataclass(frozen=True)
class ProcessFacts:
    """What the OS says about the process that owns a candidate window."""
    window_pid: int          # PID resolved from the window handle
    process_pid: int         # PID reported by the process listing
    exe_path: str
    cmdline: tuple[str, ...]
    title: str


@dataclass(frozen=True)
class WindowPolicy:
    expected_exe: str
    expected_profile: str
    allowed_titles: tuple[str, ...] = field(default_factory=tuple)
    required_flag: str = "--remote-debugging-pipe"


def _norm(p: str) -> str:
    return str(PureWindowsPath(p)).replace("\\", "/").rstrip("/").lower()


def window_is_automation_chrome(f: ProcessFacts, pol: WindowPolicy) -> bool:
    """True only for the dedicated automation browser.

    A window qualifies only if ALL hold: handle->PID matches the process, the
    executable path matches, the debugging-pipe flag is present, the user-data
    dir is exactly the automation profile, it is a top-level (non ``--type=``)
    process, and the title is on the allowlist. A decoy Chrome on another
    profile fails the profile check.
    """
    if f.window_pid != f.process_pid:
        return False
    if _norm(f.exe_path) != _norm(pol.expected_exe):
        return False
    if pol.required_flag not in f.cmdline:
        return False
    profiles = [a.split("=", 1)[1] for a in f.cmdline if a.startswith("--user-data-dir=")]
    if len(profiles) != 1 or _norm(profiles[0]) != _norm(pol.expected_profile):
        return False
    if any(a.startswith("--type=") for a in f.cmdline):
        return False
    return f.title in pol.allowed_titles


def summarize_controls(tree: dict, label_by_native_id: dict[str, str]) -> list[str]:
    """Reduce a native UI tree to a sorted set of known control LABELS only.

    Titles, URLs and text values are never returned, and the page document
    subtree is not traversed. Native ids are Chrome-build specific (fragile).
    """
    found: set[str] = set()

    def walk(node: dict) -> None:
        if node.get("role") == "document":
            return
        key = (node.get("native_id") or {}).get("value")
        if key in label_by_native_id:
            found.add(label_by_native_id[key])
        for child in node.get("children", []):
            walk(child)

    walk(tree)
    return sorted(found)

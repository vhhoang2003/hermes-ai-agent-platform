#!/usr/bin/env python3
"""Fallback release scanner (regex + entropy) for secrets and personal data. Complements gitleaks.

  python scripts/scan_release.py [path]     exit 1 if anything is found

Matches are never echoed in full (only the first 6 characters), so the scan output is safe to share.
"""
import math
import re
import sys
from pathlib import Path

PATTERNS = {
    "private-key": r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----",
    "bearer": r"(?i)bearer\s+[a-z0-9_\-\.=]{20,}",
    "openai/anthropic-style": r"\bsk-[A-Za-z0-9_\-]{20,}",
    "google-api-key": r"\bAIza[0-9A-Za-z_\-]{30,}",
    "github-token": r"\bgh[pousr]_[A-Za-z0-9]{30,}",
    "telegram-bot-token": r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b",
    "jwt": r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}",
    "email-address": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "windows-user-path": r"(?i)C:[\\/]+Users[\\/]+(?!<|you|user\b)[A-Za-z0-9_.-]+",
    "uuid": r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b",
    "long-numeric-id": r"\b\d{9,12}\b",
    "assigned-secret": r"(?i)(api[_-]?key|secret|token|passwd|password)\s*[:=]\s*['\"][^'\"\s]{12,}['\"]",
}
ALLOW_EMAIL = {"noreply@github.com"}
SKIP_DIRS = {".git", "__pycache__", "node_modules"}


def entropy(s: str) -> float:
    """Shannon entropy in bits per character."""
    return -sum(s.count(c) / len(s) * math.log2(s.count(c) / len(s)) for c in set(s))


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1])
    me = Path(__file__).resolve()
    findings = []
    for p in root.rglob("*"):
        if not p.is_file() or SKIP_DIRS & set(p.parts) or p.resolve() == me:
            continue
        try:
            txt = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            findings.append((p, "binary-or-unreadable", ""))
            continue
        for name, pat in PATTERNS.items():
            for m in re.finditer(pat, txt):
                if name == "email-address" and m.group(0) in ALLOW_EMAIL:
                    continue
                findings.append((p, name, m.group(0)[:6] + "..."))
        for m in re.finditer(r"[A-Za-z0-9+/_\-=]{32,}", txt):
            if entropy(m.group(0)) > 4.5:
                findings.append((p, "high-entropy", m.group(0)[:6] + "..."))
    for p, n, s in findings:
        print(f"{p.relative_to(root)}: {n} {s}")
    print(f"{len(findings)} finding(s)")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()

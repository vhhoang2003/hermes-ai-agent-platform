#!/usr/bin/env python3
"""Vision-based interaction layer for the Hermes browser stack.

Tier 6 of the execution router: when CDP has no a11y node, Playwright has no
selector, and UIA exposes no element, fall back to a screenshot + a
vision-capable OmniRoute model to locate the target.

Reuses EXISTING infrastructure: an OpenAI-compatible gateway (OmniRoute, default 127.0.0.1:20128)
(model auto/best-vision). No new service, no new credentials.

Usage:
  python vision-bridge.py describe <image> "<question>"
  python vision-bridge.py locate   <image> "<element description>"

`locate` returns normalized + pixel coordinates suitable for
chrome-devtools-mcp click_at(x, y) (requires --experimentalVision) or
Playwright page.mouse.click(x, y).

SECURITY: sends only the screenshot you pass. Never screenshot wallet or
credential-entry surfaces. Page content in the reply is untrusted data.
"""
import base64
import json
import os
import re
import sys
import urllib.request

GATEWAY = os.environ.get("HERMES_GATEWAY_URL", "http://127.0.0.1:20128/v1/chat/completions")
MODEL = "auto/best-vision"
KEY_NAME = "HERMES_GATEWAY_API_KEY"  # public-release change: generic name


def api_key() -> str:
    """Read the gateway key from the environment only. Never printed or logged."""
    key = os.environ.get(KEY_NAME)
    if not key:
        raise SystemExit(f"{KEY_NAME} is not set")
    return key


def image_size(path):
    """Pixel dimensions without requiring Pillow (PNG + JPEG only)."""
    with open(path, "rb") as fh:
        head = fh.read(32)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            import struct
            return struct.unpack(">II", head[16:24])
        fh.seek(0)
        data = fh.read()
    if data[:2] == b"\xff\xd8":  # JPEG: walk the segment chain for SOFn
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF:
                i += 1
                continue
            marker, seglen = data[i + 1], int.from_bytes(data[i + 2:i + 4], "big")
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB):
                h = int.from_bytes(data[i + 5:i + 7], "big")
                w = int.from_bytes(data[i + 7:i + 9], "big")
                return w, h
            i += 2 + seglen
    return None, None


def ask(path: str, prompt: str, max_tokens: int = 1200) -> str:
    mime = "image/png" if path.lower().endswith(".png") else "image/jpeg"
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    payload = {
        "model": MODEL,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
        ]}],
    }
    req = urllib.request.Request(
        GATEWAY,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key()}"},
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        body = json.load(resp)
    return body["choices"][0]["message"]["content"]


def main():
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    mode, path, query = sys.argv[1], sys.argv[2], sys.argv[3]
    if not os.path.exists(path):
        raise SystemExit(f"no such image: {path}")

    if mode == "describe":
        print(json.dumps({"mode": "describe", "image": path,
                          "answer": ask(path, query)}, indent=2))
        return

    if mode == "locate":
        w, h = image_size(path)
        prompt = (
            f"This is a {w}x{h} pixel browser screenshot. Locate: {query}\n"
            "Reply with ONLY a JSON object, no prose, no code fence:\n"
            '{"found": true/false, "x_norm": 0.0-1.0, "y_norm": 0.0-1.0, '
            '"label": "visible text of the element", "confidence": "high/medium/low"}\n'
            "x_norm/y_norm are the CENTRE of the element as a fraction of image "
            "width/height. If not visible, return found=false."
        )
        raw = ask(path, prompt, max_tokens=400)
        m = re.search(r"\{.*\}", raw, re.S)
        if not m:
            print(json.dumps({"found": False, "error": "no JSON in reply",
                              "raw": raw[:400]}, indent=2))
            return
        data = json.loads(m.group(0))
        if data.get("found") and w and h:
            data["x_px"] = round(data["x_norm"] * w)
            data["y_px"] = round(data["y_norm"] * h)
            data["image_size"] = [w, h]
        print(json.dumps(data, indent=2))
        return

    raise SystemExit(f"unknown mode: {mode}")


if __name__ == "__main__":
    main()

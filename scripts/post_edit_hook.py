#!/usr/bin/env python3
"""
apple-craft Post-Edit Guard Hook (stdlib-only)
Reads PostToolUse JSON payload from stdin (Claude Code / Antigravity hook format),
inspects the edited file path, and runs apple_lint.py or swiftui_lint.py on that
single file. Always exits 0 (advisory) unless --strict is passed.
"""

import json
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
WEB_EXTS = {".css", ".scss", ".tsx", ".jsx", ".html", ".vue", ".svelte"}


def extract_path(payload: dict) -> str:
    tool_input = payload.get("tool_input") or payload.get("input") or {}
    for key in ("file_path", "path", "Path", "TargetFile"):
        val = tool_input.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    return ""


def main() -> int:
    strict = "--strict" in sys.argv
    raw = sys.stdin.read().strip()
    if not raw:
        return 0
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return 0

    target_str = extract_path(payload)
    if not target_str:
        return 0

    target = Path(target_str)
    if not target.exists() or not target.is_file():
        return 0

    ext = target.suffix.lower()
    if ext in WEB_EXTS:
        linter = SCRIPTS_DIR / "apple_lint.py"
    elif ext == ".swift":
        linter = SCRIPTS_DIR / "swiftui_lint.py"
    else:
        return 0

    res = subprocess.run(
        [sys.executable, str(linter), str(target), "--fail-on", "medium"],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        print(f"[apple-craft hook] {target.name}:")
        print(res.stdout.strip())
        return 1 if strict else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())

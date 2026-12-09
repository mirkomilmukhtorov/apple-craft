#!/usr/bin/env python3
"""
Apple Craft SwiftUI Static Linter (stdlib-only)
Scans .swift files for Apple HIG, Dynamic Type, accessibility, and modern SwiftUI regressions.
Supports inline suppression via `// swiftui-lint-disable-next-line <rule-id>`.
"""

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, List, Set

SKIP_DIRS = {".git", ".build", "DerivedData", "Pods", "Carthage", "node_modules", ".swiftpm"}
SEVERITY_RANK = {"none": 0, "low": 1, "medium": 2, "high": 3}

RE_UISCREEN_MAIN = re.compile(r"\bUIScreen\.main\b")
RE_FOREGROUND_COLOR = re.compile(r"\.foregroundColor\s*\(")
RE_FIXED_SYSTEM_FONT = re.compile(r"\.font\s*\(\s*\.system\s*\(\s*size\s*:")
RE_CAPTION2 = re.compile(r"\.caption2\b")
RE_ANIMATION_CALL = re.compile(r"\.animation\s*\(([^)]*)\)")
RE_SMALL_FRAME = re.compile(r"\.frame\s*\(([^)]*)\)")
RE_FRAME_DIM = re.compile(r"\b(?:width|height)\s*:\s*(\d+(?:\.\d+)?)")
RE_BUTTON_ICON_ONLY = re.compile(
    r"Button\s*\([^)]*\)\s*\{\s*Image\s*\(\s*systemName\s*:", re.DOTALL
)
RE_DISABLE_LINE = re.compile(r"swiftui-lint-disable-next-line(?:\s+([a-z0-9-,\s]+))?")


@dataclass
class Finding:
    severity: str
    file: str
    line: int
    rule: str
    detail: str
    fix: str


def iter_swift_files(targets: Iterable[str]) -> List[Path]:
    found: List[Path] = []
    for raw in targets:
        path = Path(raw)
        if not path.exists():
            print(f"Warning: path not found: {raw}", file=sys.stderr)
            continue
        if path.is_file():
            if path.suffix.lower() == ".swift":
                found.append(path)
            continue
        for root, dirs, files in os.walk(path):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
            for fname in sorted(files):
                if fname.lower().endswith(".swift"):
                    found.append(Path(root) / fname)
    return found


def disabled_rules_for_line(prev_line: str) -> Set[str]:
    match = RE_DISABLE_LINE.search(prev_line)
    if not match:
        return set()
    raw = (match.group(1) or "").strip()
    if not raw:
        return {"*"}
    return {tok.strip() for tok in re.split(r"[,\s]+", raw) if tok.strip()}


def is_disabled(disabled: Set[str], rule: str) -> bool:
    return "*" in disabled or rule in disabled


def lint_swift_file(path: Path) -> List[Finding]:
    try:
        raw_text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError as err:
        print(f"Warning: could not read {path}: {err}", file=sys.stderr)
        return []

    findings: List[Finding] = []
    lines = raw_text.splitlines()

    for idx, line in enumerate(lines, start=1):
        prev_line = lines[idx - 2] if idx >= 2 else ""
        disabled = disabled_rules_for_line(prev_line)
        stripped = line.strip()
        if not stripped or stripped.startswith("//") or stripped.startswith("/*") or stripped.startswith("*"):
            continue
        code = stripped.split("//", 1)[0]

        if RE_UISCREEN_MAIN.search(code) and not is_disabled(disabled, "no-uiscreen-main"):
            findings.append(
                Finding(
                    severity="HIGH",
                    file=str(path),
                    line=idx,
                    rule="no-uiscreen-main",
                    detail="`UIScreen.main` is deprecated and breaks on iPad multitasking and folding displays",
                    fix="Use `containerRelativeFrame()`, `GeometryReader`, or `@Environment(\\.displayScale)`",
                )
            )

        if RE_FOREGROUND_COLOR.search(code) and not is_disabled(disabled, "no-deprecated-foreground-color"):
            findings.append(
                Finding(
                    severity="MEDIUM",
                    file=str(path),
                    line=idx,
                    rule="no-deprecated-foreground-color",
                    detail="`.foregroundColor()` is deprecated in modern SwiftUI",
                    fix="Replace with `.foregroundStyle()` for vibrant and hierarchical style support",
                )
            )

        if RE_FIXED_SYSTEM_FONT.search(code) and not is_disabled(disabled, "no-fixed-font-size"):
            findings.append(
                Finding(
                    severity="MEDIUM",
                    file=str(path),
                    line=idx,
                    rule="no-fixed-font-size",
                    detail="Hardcoded `.font(.system(size:))` ignores Dynamic Type accessibility scaling",
                    fix="Use semantic text styles (`.body`, `.headline`, `.title2`) or `@ScaledMetric`",
                )
            )

        if RE_CAPTION2.search(code) and not is_disabled(disabled, "no-caption2"):
            findings.append(
                Finding(
                    severity="LOW",
                    file=str(path),
                    line=idx,
                    rule="no-caption2",
                    detail="`.caption2` is very small and hurts legibility",
                    fix="Prefer `.footnote` or `.caption` for supporting metadata",
                )
            )

        for anim_match in RE_ANIMATION_CALL.finditer(code):
            inner = anim_match.group(1)
            if "value:" not in inner and not is_disabled(disabled, "no-implicit-animation"):
                findings.append(
                    Finding(
                        severity="MEDIUM",
                        file=str(path),
                        line=idx,
                        rule="no-implicit-animation",
                        detail="`.animation(...)` without `value:` is deprecated and animates unintended state changes",
                        fix="Pass an explicit `value:` parameter: `.animation(AppleMotion.standard, value: state)`",
                    )
                )

        # Check interactive button/control lines with fixed width/height < 44pt
        if "Button" in code or "onTapGesture" in code:
            for fm in RE_SMALL_FRAME.finditer(code):
                dims = [float(v) for v in RE_FRAME_DIM.findall(fm.group(1))]
                if any(0 < d < 44 for d in dims) and "minHeight" not in fm.group(1):
                    if not is_disabled(disabled, "no-small-fixed-target"):
                        findings.append(
                            Finding(
                                severity="MEDIUM",
                                file=str(path),
                                line=idx,
                                rule="no-small-fixed-target",
                                detail="Interactive control frame below Apple HIG 44x44pt minimum target",
                                fix="Ensure interactive hit region is at least 44x44pt via `minWidth`/`minHeight` + `.contentShape()`",
                            )
                        )

    # Multi-line scan for unlabeled icon-only Button { Image(systemName: ...) }
    for match in RE_BUTTON_ICON_ONLY.finditer(raw_text):
        start_pos = match.start()
        line_no = raw_text.count("\n", 0, start_pos) + 1
        prev_line = lines[line_no - 2] if line_no >= 2 else ""
        disabled = disabled_rules_for_line(prev_line)
        snippet_after = raw_text[start_pos : min(len(raw_text), start_pos + 240)]
        if ".accessibilityLabel" not in snippet_after and not is_disabled(disabled, "no-unlabeled-icon-button"):
            findings.append(
                Finding(
                    severity="HIGH",
                    file=str(path),
                    line=line_no,
                    rule="no-unlabeled-icon-button",
                    detail="Icon-only `Button` with `Image(systemName:)` lacks an accessible label",
                    fix='Use `Button("Action Title", systemImage: "...")` or attach `.accessibilityLabel(...)`',
                )
            )

    findings.sort(key=lambda f: (f.file, f.line, f.rule))
    return findings


def render_table(findings: List[Finding]) -> str:
    if not findings:
        return "Verdict: Approve — 0 SwiftUI Apple Craft lint findings."
    has_high = any(f.severity == "HIGH" for f in findings)
    verdict = "Block" if has_high else "Needs changes"
    lines = [
        f"Verdict: {verdict} ({len(findings)} finding{'s' if len(findings) != 1 else ''})",
        "",
        "| Severity | Location | Rule | Detail | Fix |",
        "| --- | --- | --- | --- | --- |",
    ]
    for f in findings:
        lines.append(f"| `{f.severity}` | `{f.file}:{f.line}` | `{f.rule}` | {f.detail} | {f.fix} |")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Apple Craft SwiftUI Static Linter")
    parser.add_argument("paths", nargs="+", help="Swift files or directories to scan")
    parser.add_argument("--format", choices=("table", "json"), default="table")
    parser.add_argument("--fail-on", choices=("high", "medium", "low", "none"), default="high")
    args = parser.parse_args()

    files = iter_swift_files(args.paths)
    findings: List[Finding] = []
    for fpath in files:
        findings.extend(lint_swift_file(fpath))

    if args.format == "json":
        print(
            json.dumps(
                {
                    "files_scanned": len(files),
                    "findings_count": len(findings),
                    "findings": [asdict(f) for f in findings],
                },
                indent=2,
            )
        )
    else:
        print(render_table(findings))

    threshold = SEVERITY_RANK[args.fail_on]
    if threshold > 0 and any(SEVERITY_RANK[f.severity.lower()] >= threshold for f in findings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

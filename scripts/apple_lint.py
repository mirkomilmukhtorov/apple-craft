#!/usr/bin/env python3
"""
Apple Craft Static Anti-Slop & Motion Linter (stdlib-only)
Scans CSS/SCSS/TSX/JSX/HTML/Vue/Svelte files for mechanical UI craft regressions.
Supports inline suppression via `apple-lint-disable-next-line <rule-id>`.
"""

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, List, Set

SUPPORTED_EXTENSIONS = {".css", ".scss", ".tsx", ".jsx", ".html", ".vue", ".svelte"}
CSS_EXTENSIONS = {".css", ".scss"}
MARKUP_EXTENSIONS = {".tsx", ".jsx", ".html", ".vue", ".svelte"}
SKIP_DIRS = {
    "node_modules",
    ".git",
    ".next",
    "dist",
    "build",
    "out",
    "coverage",
    "__pycache__",
    ".venv",
    ".turbo",
}

SEVERITY_RANK = {"none": 0, "low": 1, "medium": 2, "high": 3}

RE_TRANSITION_ALL_CSS = re.compile(r"\btransition(?:-property)?\s*:\s*all\b")
RE_TRANSITION_ALL_TW = re.compile(r"(?<![-\w])transition-all(?![-\w])")
RE_EASE_IN = re.compile(r"(?<![-\w])ease-in(?!-out)(?![-\w])")
RE_CSS_MOTION_DECL = re.compile(r"\b(?:transition|animation)(?:-[a-z-]+)?\s*:")
RE_CLASS_ATTR = re.compile(r"\bclass(?:Name)?\s*=\s*[\"'`{][^\"'`}]*(?<![-\w])ease-in(?!-out)(?![-\w])")
RE_SCALE_ZERO_CSS = re.compile(r"\bscale\(\s*0\s*\)")
RE_SCALE_ZERO_TW = re.compile(r"(?<![-\w])scale-0(?![-\w])")
RE_DIV_ONCLICK = re.compile(r"<(?:div|span)\b[^>]*\bonClick\s*=", re.IGNORECASE)
RE_OUTLINE_NONE_CSS = re.compile(r"\boutline\s*:\s*(?:none|0)\b")
RE_OUTLINE_NONE_TW = re.compile(r"(?<![-\w])outline-none(?![-\w])")
RE_TINTED_OUTLINE_TW = re.compile(r"(?<![-\w])outline-(?:slate|zinc|gray|neutral|stone)-\d+")
RE_EYEBROW_TW = re.compile(r"\buppercase\b.*\btracking-(?:wider|widest)\b|\btracking-(?:wider|widest)\b.*\buppercase\b")
RE_SMALL_TEXT_TW = re.compile(r"\b(?:text-xs|text-\[1[012]px\])\b")
RE_DISABLE_LINE = re.compile(r"apple-lint-disable-next-line(?:\s+([a-z0-9-,\s]+))?")


@dataclass
class Finding:
    severity: str  # HIGH | MEDIUM | LOW
    file: str
    line: int
    rule: str
    detail: str
    fix: str


def iter_files(targets: Iterable[str]) -> List[Path]:
    found: List[Path] = []
    for raw in targets:
        path = Path(raw)
        if not path.exists():
            print(f"Warning: path not found: {raw}", file=sys.stderr)
            continue
        if path.is_file():
            if path.suffix.lower() in SUPPORTED_EXTENSIONS:
                found.append(path)
            continue
        for root, dirs, files in os.walk(path):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
            for fname in sorted(files):
                fpath = Path(root) / fname
                if fpath.suffix.lower() in SUPPORTED_EXTENSIONS:
                    found.append(fpath)
    return found


def strip_css_comments(text: str) -> str:
    return re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.DOTALL)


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


def lint_css_structure(path: Path, raw_text: str, raw_lines: List[str]) -> List[Finding]:
    findings: List[Finding] = []
    clean = strip_css_comments(raw_text)

    # 1. Check reduced-motion coverage if stylesheet defines transitions or animations
    has_motion = bool(re.search(r"@keyframes\b|\btransition\s*:|\banimation\s*:", clean))
    has_reduced = "prefers-reduced-motion" in clean
    if has_motion and not has_reduced:
        findings.append(
            Finding(
                severity="MEDIUM",
                file=str(path),
                line=1,
                rule="missing-reduced-motion",
                detail="Stylesheet declares motion without any @media (prefers-reduced-motion) rule",
                fix="Add @media (prefers-reduced-motion: reduce) fallback or gate motion under no-preference",
            )
        )

    # 2. Check :hover blocks mutating transform/scale outside @media (hover: hover)
    lines = clean.splitlines()
    media_hover_depth = 0
    brace_depth = 0
    in_hover_rule = False
    hover_start_depth = 0

    for idx, line in enumerate(lines, start=1):
        prev_raw = raw_lines[idx - 2] if idx >= 2 else ""
        disabled = disabled_rules_for_line(prev_raw)
        stripped = line.strip()

        if "@media" in stripped and "hover: hover" in stripped and "{" in stripped:
            media_hover_depth = brace_depth + 1

        if ":hover" in stripped and "{" in stripped and media_hover_depth == 0:
            in_hover_rule = True
            hover_start_depth = brace_depth + 1

        if in_hover_rule and re.search(r"\b(?:transform|scale)\s*:", stripped):
            if not is_disabled(disabled, "hover-transform-ungated"):
                findings.append(
                    Finding(
                        severity="LOW",
                        file=str(path),
                        line=idx,
                        rule="hover-transform-ungated",
                        detail=":hover transform/scale is not gated behind @media (hover: hover)",
                        fix="Wrap hover transform in @media (hover: hover) and (pointer: fine) so touch taps never stick",
                    )
                )

        brace_depth += stripped.count("{") - stripped.count("}")
        if in_hover_rule and brace_depth < hover_start_depth:
            in_hover_rule = False
        if media_hover_depth > 0 and brace_depth < media_hover_depth:
            media_hover_depth = 0

    return findings


def lint_file(path: Path) -> List[Finding]:
    try:
        raw_text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError as err:
        print(f"Warning: could not read {path}: {err}", file=sys.stderr)
        return []

    findings: List[Finding] = []
    ext = path.suffix.lower()
    raw_lines = raw_text.splitlines()
    scan_lines = strip_css_comments(raw_text).splitlines() if ext in CSS_EXTENSIONS else raw_lines

    for idx, line in enumerate(scan_lines, start=1):
        prev_raw = raw_lines[idx - 2] if idx >= 2 else ""
        disabled = disabled_rules_for_line(prev_raw)
        stripped = line.strip()
        if not stripped or stripped.startswith("//") or stripped.startswith("*"):
            continue

        # 1. transition: all / transition-all (support CSS inside <style> blocks in .html/.vue/.svelte too)
        if RE_TRANSITION_ALL_CSS.search(stripped) or (
            ext in MARKUP_EXTENSIONS and RE_TRANSITION_ALL_TW.search(stripped)
        ):
            if not is_disabled(disabled, "no-transition-all"):
                findings.append(
                    Finding(
                        severity="MEDIUM",
                        file=str(path),
                        line=idx,
                        rule="no-transition-all",
                        detail="Broad `transition: all` / `transition-all` animates layout properties unintentionally",
                        fix="List exact compositor properties (e.g. `transition-[transform,opacity]`)",
                    )
                )

        # 2. ease-in (sluggish UI entrance — match CSS motion declarations or class attributes only, never prose)
        ease_in_hit = (
            (RE_CSS_MOTION_DECL.search(stripped) and RE_EASE_IN.search(stripped))
            or (ext in MARKUP_EXTENSIONS and RE_CLASS_ATTR.search(stripped))
        )
        if ease_in_hit:
            if not is_disabled(disabled, "no-ease-in-ui"):
                findings.append(
                    Finding(
                        severity="MEDIUM",
                        file=str(path),
                        line=idx,
                        rule="no-ease-in-ui",
                        detail="`ease-in` delays initial movement and feels sluggish on UI transitions",
                        fix="Use `--ease-apple-out` (`cubic-bezier(0.33, 1, 0.68, 1)`) or `ease-out`",
                    )
                )

        # 3. scale(0) / scale-0 entry trap
        if (ext in CSS_EXTENSIONS and RE_SCALE_ZERO_CSS.search(stripped)) or (
            ext in MARKUP_EXTENSIONS and RE_SCALE_ZERO_TW.search(stripped)
        ):
            if not is_disabled(disabled, "no-scale-zero"):
                findings.append(
                    Finding(
                        severity="MEDIUM",
                        file=str(path),
                        line=idx,
                        rule="no-scale-zero",
                        detail="Animating from `scale(0)` / `scale-0` looks unnatural",
                        fix="Start from `scale(0.95)` + `opacity: 0` (or `scale(0.25)` + `blur(4px)` for icon swaps)",
                    )
                )

        # 4. outline: none without focus-visible replacement
        if RE_OUTLINE_NONE_CSS.search(stripped):
            if "focus-visible" not in stripped and "box-shadow" not in stripped:
                if not is_disabled(disabled, "no-outline-none"):
                    findings.append(
                        Finding(
                            severity="HIGH",
                            file=str(path),
                            line=idx,
                            rule="no-outline-none",
                            detail="`outline: none/0` removes keyboard focus visibility",
                            fix="Keep visible `:focus-visible` outline or pair with an explicit accessible focus ring",
                        )
                    )
        elif ext in MARKUP_EXTENSIONS and RE_OUTLINE_NONE_TW.search(stripped):
            if "focus-visible:" not in stripped and "ring-" not in stripped:
                if not is_disabled(disabled, "no-outline-none"):
                    findings.append(
                        Finding(
                            severity="HIGH",
                            file=str(path),
                            line=idx,
                            rule="no-outline-none",
                            detail="`outline-none` without a `focus-visible:` replacement hides keyboard focus",
                            fix="Add `focus-visible:outline-2 focus-visible:outline-offset-2` or a visible focus ring",
                        )
                    )

        # 5. Markup-specific checks
        if ext in MARKUP_EXTENSIONS:
            if RE_DIV_ONCLICK.search(stripped) and "role=" not in stripped:
                if not is_disabled(disabled, "no-div-onclick"):
                    findings.append(
                        Finding(
                            severity="HIGH",
                            file=str(path),
                            line=idx,
                            rule="no-div-onclick",
                            detail="Clickable `<div>`/`<span>` without semantic element breaks keyboard access",
                            fix="Use `<button type=\"button\">` for actions or `<a href>` / `<Link>` for navigation",
                        )
                    )

            if RE_TINTED_OUTLINE_TW.search(stripped):
                if not is_disabled(disabled, "no-tinted-image-outline"):
                    findings.append(
                        Finding(
                            severity="LOW",
                            file=str(path),
                            line=idx,
                            rule="no-tinted-image-outline",
                            detail="Tinted neutral outline (`outline-slate/zinc/gray-*`) looks muddy on images",
                            fix="Use pure neutral `outline-black/10 dark:outline-white/10` with `-outline-offset-1`",
                        )
                    )

            if RE_EYEBROW_TW.search(stripped) and RE_SMALL_TEXT_TW.search(stripped):
                if not is_disabled(disabled, "no-uppercase-eyebrow"):
                    findings.append(
                        Finding(
                            severity="LOW",
                            file=str(path),
                            line=idx,
                            rule="no-uppercase-eyebrow",
                            detail="Uppercase wide-tracked small eyebrow kicker adds template noise",
                            fix="Remove the eyebrow kicker and let a sentence-case heading carry hierarchy",
                        )
                    )

    if ext in CSS_EXTENSIONS:
        findings.extend(lint_css_structure(path, raw_text, raw_lines))

    return findings


def render_table(findings: List[Finding]) -> str:
    if not findings:
        return "Verdict: Approve — 0 Apple Craft lint findings."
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
    parser = argparse.ArgumentParser(description="Apple Craft Static Anti-Slop & Motion Linter")
    parser.add_argument("paths", nargs="+", help="Files or directories to scan")
    parser.add_argument(
        "--format",
        choices=("table", "json"),
        default="table",
        help="Output format (default: table)",
    )
    parser.add_argument(
        "--fail-on",
        choices=("high", "medium", "low", "none"),
        default="high",
        help="Minimum severity that causes a non-zero exit code (default: high)",
    )
    args = parser.parse_args()

    files = iter_files(args.paths)
    findings: List[Finding] = []
    for fpath in files:
        findings.extend(lint_file(fpath))

    if args.format == "json":
        payload = {
            "files_scanned": len(files),
            "findings_count": len(findings),
            "findings": [asdict(f) for f in findings],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(render_table(findings))

    threshold = SEVERITY_RANK[args.fail_on]
    if threshold > 0 and any(SEVERITY_RANK[f.severity.lower()] >= threshold for f in findings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

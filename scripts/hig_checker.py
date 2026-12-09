#!/usr/bin/env python3
"""
Apple HIG & WCAG Compliance Checker (stdlib-only)
Quantitative checks for contrast ratios (4.5:1 normal, 3.0:1 large/UI),
44x44pt tap targets, concentric corner radii, and JSON batch scorecards.
"""

import argparse
import json
import sys


def calculate_luminance(hex_color: str) -> float:
    """Calculates relative luminance (WCAG 2.x) for a 6-digit or 3-digit hex color."""
    cleaned = hex_color.strip().lstrip("#")
    if len(cleaned) == 3:
        cleaned = "".join(c * 2 for c in cleaned)
    if len(cleaned) != 6:
        raise ValueError(f"Invalid hex color: {hex_color!r} (expected #RRGGBB or #RGB)")

    r, g, b = [int(cleaned[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]

    def adjust(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * adjust(r) + 0.7152 * adjust(g) + 0.0722 * adjust(b)


def check_contrast(fg: str, bg: str) -> float:
    """Returns rounded WCAG contrast ratio between foreground and background hex colors."""
    l1 = calculate_luminance(fg)
    l2 = calculate_luminance(bg)
    if l1 < l2:
        l1, l2 = l2, l1
    return round((l1 + 0.05) / (l2 + 0.05), 2)


def expected_concentric_outer(inner: float, padding: float) -> float:
    """Returns concentric outer radius (outer = inner + padding)."""
    return round(inner + padding, 2)


def _fmt_num(val: float) -> str:
    return str(int(val)) if float(val).is_integer() else f"{val:g}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Apple HIG & WCAG Compliance Checker")
    subparsers = parser.add_subparsers(dest="command", help="Compliance command")

    contrast_parser = subparsers.add_parser("contrast", help="Check contrast ratio")
    contrast_parser.add_argument("fg", help="Foreground hex (e.g. #1D1D1F)")
    contrast_parser.add_argument("bg", help="Background hex (e.g. #FFFFFF)")
    contrast_parser.add_argument(
        "--large",
        action="store_true",
        help="Use 3.0:1 threshold (large text >= 18pt / 24px, 14pt bold, or UI boundaries)",
    )

    target_parser = subparsers.add_parser("target", help="Check tap target size (points/px)")
    target_parser.add_argument("width", type=int, help="Width in pt/px")
    target_parser.add_argument("height", type=int, help="Height in pt/px")
    target_parser.add_argument(
        "--min",
        dest="min_size",
        type=int,
        default=44,
        help="Minimum dimension (default: 44 for Apple HIG; use 48 for Android, 40 for dense desktop)",
    )

    concentric_parser = subparsers.add_parser(
        "concentric",
        help="Compute or verify concentric border radius (outer = inner + padding)",
    )
    concentric_parser.add_argument("inner", type=float, help="Inner element radius (px/pt)")
    concentric_parser.add_argument("padding", type=float, help="Padding between inner and outer (px/pt)")
    concentric_parser.add_argument(
        "--outer",
        type=float,
        default=None,
        help="Actual outer radius to verify against inner + padding (tolerance +-1px)",
    )

    batch_parser = subparsers.add_parser("batch", help="Batch check from JSON file")
    batch_parser.add_argument("file", help="Path to JSON file")

    args = parser.parse_args()

    if args.command == "contrast":
        try:
            ratio = check_contrast(args.fg, args.bg)
        except ValueError as err:
            print(f"Error: {err}", file=sys.stderr)
            return 2
        threshold = 3.0 if args.large else 4.5
        status = "PASSED" if ratio >= threshold else "FAILED"
        print(f"Contrast Ratio: {ratio}:1 (min {threshold}:1) [{status}]")
        if status == "FAILED":
            print(f"Recommendation: Increase contrast to at least {threshold}:1.")
            return 1
        return 0

    if args.command == "target":
        if args.width < args.min_size or args.height < args.min_size:
            print(f"Tap Target: {args.width}x{args.height} (min {args.min_size}x{args.min_size}) [FAILED]")
            print(f"Recommendation: Expand hit region to at least {args.min_size}x{args.min_size}.")
            return 1
        print(f"Tap Target: {args.width}x{args.height} (min {args.min_size}x{args.min_size}) [PASSED]")
        return 0

    if args.command == "concentric":
        if args.inner < 0 or args.padding < 0:
            print("Error: inner and padding must be non-negative.", file=sys.stderr)
            return 2
        if args.padding > 24:
            print(
                f"Note: padding {_fmt_num(args.padding)}px > 24px — treat outer and inner as independent surfaces."
            )
            return 0
        expected = expected_concentric_outer(args.inner, args.padding)
        if args.outer is None:
            print(
                f"Recommended Outer Radius: {_fmt_num(expected)}px "
                f"(inner {_fmt_num(args.inner)} + padding {_fmt_num(args.padding)})"
            )
            return 0
        diff = abs(args.outer - expected)
        if diff <= 1.0:
            print(
                f"Concentric Radius: outer {_fmt_num(args.outer)}px matches "
                f"expected {_fmt_num(expected)}px [PASSED]"
            )
            return 0
        print(
            f"Concentric Radius: outer {_fmt_num(args.outer)}px != "
            f"expected {_fmt_num(expected)}px (inner {_fmt_num(args.inner)} + padding {_fmt_num(args.padding)}) [FAILED]"
        )
        return 1

    if args.command == "batch":
        results = {"score": 100, "violations": []}
        try:
            with open(args.file, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            for item in data.get("checks", []):
                check_type = item.get("type")
                name = item.get("name", "element")
                if check_type == "contrast":
                    threshold = 3.0 if item.get("large") else 4.5
                    ratio = check_contrast(item["fg"], item["bg"])
                    if ratio < threshold:
                        results["violations"].append(
                            f"Contrast {ratio}:1 (< {threshold}:1) fails for {name}"
                        )
                        results["score"] = max(0, results["score"] - 10)
                elif check_type == "target":
                    min_size = int(item.get("min", 44))
                    w, h = int(item["w"]), int(item["h"])
                    if w < min_size or h < min_size:
                        results["violations"].append(
                            f"Target {w}x{h} (< {min_size}x{min_size}) small for {name}"
                        )
                        results["score"] = max(0, results["score"] - 10)
                elif check_type == "concentric":
                    inner = float(item["inner"])
                    padding = float(item["padding"])
                    outer = float(item["outer"])
                    if padding <= 24:
                        expected = expected_concentric_outer(inner, padding)
                        if abs(outer - expected) > 1.0:
                            results["violations"].append(
                                f"Concentric outer {_fmt_num(outer)}px != expected {_fmt_num(expected)}px for {name}"
                            )
                            results["score"] = max(0, results["score"] - 10)
            print(json.dumps(results, indent=2))
            return 1 if results["violations"] else 0
        except Exception as err:
            print(f"Error: {err}", file=sys.stderr)
            return 2

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())

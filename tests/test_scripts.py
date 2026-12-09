import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HIG_CHECKER = REPO_ROOT / "scripts" / "hig_checker.py"
APPLE_LINT = REPO_ROOT / "scripts" / "apple_lint.py"


def run_script(script: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestHigChecker(unittest.TestCase):
    def test_contrast_pass_and_fail(self) -> None:
        ok = run_script(HIG_CHECKER, "contrast", "#5A5A5F", "#F5F5F7")
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        self.assertIn("[PASSED]", ok.stdout)

        bad = run_script(HIG_CHECKER, "contrast", "#8E8E93", "#FFFFFF")
        self.assertEqual(bad.returncode, 1)
        self.assertIn("[FAILED]", bad.stdout)

        large_ok = run_script(HIG_CHECKER, "contrast", "#86868B", "#FFFFFF", "--large")
        self.assertEqual(large_ok.returncode, 0)
        self.assertIn("[PASSED]", large_ok.stdout)

    def test_contrast_invalid_hex(self) -> None:
        res = run_script(HIG_CHECKER, "contrast", "not-a-hex", "#FFFFFF")
        self.assertEqual(res.returncode, 2)

    def test_target_thresholds(self) -> None:
        self.assertEqual(run_script(HIG_CHECKER, "target", "44", "44").returncode, 0)
        self.assertEqual(run_script(HIG_CHECKER, "target", "32", "44").returncode, 1)
        self.assertEqual(run_script(HIG_CHECKER, "target", "40", "40", "--min", "40").returncode, 0)
        self.assertEqual(run_script(HIG_CHECKER, "target", "44", "44", "--min", "48").returncode, 1)

    def test_concentric_radius(self) -> None:
        calc = run_script(HIG_CHECKER, "concentric", "12", "8")
        self.assertEqual(calc.returncode, 0)
        self.assertIn("20px", calc.stdout)

        ok = run_script(HIG_CHECKER, "concentric", "12", "8", "--outer", "20")
        self.assertEqual(ok.returncode, 0)
        self.assertIn("[PASSED]", ok.stdout)

        bad = run_script(HIG_CHECKER, "concentric", "12", "8", "--outer", "12")
        self.assertEqual(bad.returncode, 1)
        self.assertIn("[FAILED]", bad.stdout)

        large_pad = run_script(HIG_CHECKER, "concentric", "12", "32", "--outer", "16")
        self.assertEqual(large_pad.returncode, 0)
        self.assertIn("independent", large_pad.stdout)

    def test_batch_scorecard(self) -> None:
        payload = {
            "checks": [
                {"type": "contrast", "name": "body", "fg": "#1D1D1F", "bg": "#FFFFFF"},
                {"type": "contrast", "name": "weak", "fg": "#CCCCCC", "bg": "#FFFFFF"},
                {"type": "target", "name": "icon", "w": 32, "h": 32},
                {"type": "concentric", "name": "card", "inner": 12, "padding": 8, "outer": 12},
            ]
        }
        with tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8") as fh:
            json.dump(payload, fh)
            fh.flush()
            res = run_script(HIG_CHECKER, "batch", fh.name)
            self.assertEqual(res.returncode, 1)
            data = json.loads(res.stdout)
            self.assertEqual(data["score"], 70)
            self.assertEqual(len(data["violations"]), 3)


class TestAppleLint(unittest.TestCase):
    def test_dogfood_starter_css_template_is_clean(self) -> None:
        template_css = REPO_ROOT / "templates" / "apple-tokens.css"
        res = run_script(APPLE_LINT, str(template_css), "--format", "json", "--fail-on", "low")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["findings_count"], 0, data["findings"])

    def test_catches_css_and_tsx_violations(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_css = Path(tmpdir) / "bad.css"
            bad_css.write_text(
                "\n".join(
                    [
                        ".btn { transition: all 300ms ease-in; }",
                        ".pop { transform: scale(0); outline: none; }",
                        ".card:hover { transform: translateY(-4px); }",
                    ]
                ),
                encoding="utf-8",
            )
            bad_tsx = Path(tmpdir) / "Bad.tsx"
            bad_tsx.write_text(
                "\n".join(
                    [
                        '<div onClick={save} className="transition-all ease-in scale-0 outline-none">',
                        '  <span className="text-xs uppercase tracking-widest">NEW</span>',
                        '  <img className="outline-slate-400" src="/x.png" alt="" />',
                        "</div>",
                    ]
                ),
                encoding="utf-8",
            )

            res = run_script(APPLE_LINT, tmpdir, "--format", "json", "--fail-on", "low")
            self.assertEqual(res.returncode, 1)
            data = json.loads(res.stdout)
            rules = {item["rule"] for item in data["findings"]}
            expected = {
                "no-transition-all",
                "no-ease-in-ui",
                "no-scale-zero",
                "no-outline-none",
                "no-div-onclick",
                "no-tinted-image-outline",
                "no-uppercase-eyebrow",
                "hover-transform-ungated",
                "missing-reduced-motion",
            }
            self.assertTrue(expected.issubset(rules), f"Missing rules: {expected - rules}")

    def test_inline_suppression_comment(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            css = Path(tmpdir) / "ok.css"
            css.write_text(
                "\n".join(
                    [
                        "/* apple-lint-disable-next-line no-transition-all */",
                        ".legacy { transition: all 150ms ease-out; }",
                        "@media (prefers-reduced-motion: reduce) { .legacy { transition: none; } }",
                    ]
                ),
                encoding="utf-8",
            )
            res = run_script(APPLE_LINT, str(css), "--format", "json", "--fail-on", "low")
            self.assertEqual(res.returncode, 0, res.stdout)


class TestSkillMetadataAndLinks(unittest.TestCase):
    def test_skill_frontmatter(self) -> None:
        text = (REPO_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        self.assertIn("name: apple-craft\n", text)
        self.assertIn("description:", text)

    def test_internal_markdown_links_resolve(self) -> None:
        md_files = [
            REPO_ROOT / "SKILL.md",
            REPO_ROOT / "README.md",
            *sorted((REPO_ROOT / "references").glob("*.md")),
        ]
        link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
        for md in md_files:
            content = md.read_text(encoding="utf-8")
            for target in link_re.findall(content):
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                clean_target = target.split("#", 1)[0]
                if not clean_target:
                    continue
                resolved = (md.parent / clean_target).resolve()
                self.assertTrue(
                    resolved.exists(),
                    f"Broken link in {md.relative_to(REPO_ROOT)}: {target}",
                )


if __name__ == "__main__":
    unittest.main()

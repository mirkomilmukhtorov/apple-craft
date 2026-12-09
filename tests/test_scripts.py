import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HIG_CHECKER = REPO_ROOT / "scripts" / "hig_checker.py"
APPLE_LINT = REPO_ROOT / "scripts" / "apple_lint.py"
SWIFTUI_LINT = REPO_ROOT / "scripts" / "swiftui_lint.py"
GEN_TOKENS = REPO_ROOT / "scripts" / "generate_tokens.py"
POST_EDIT_HOOK = REPO_ROOT / "scripts" / "post_edit_hook.py"
APPLE_AUDIT = REPO_ROOT / "scripts" / "apple_audit.mjs"
CLI_MJS = REPO_ROOT / "bin" / "cli.mjs"


def run_py(script: Path, *args: str, stdin_text: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), *args],
        input=stdin_text,
        capture_output=True,
        text=True,
        check=False,
    )


class TestHigChecker(unittest.TestCase):
    def test_contrast_pass_and_fail(self) -> None:
        ok = run_py(HIG_CHECKER, "contrast", "#5A5A5F", "#F5F5F7")
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        self.assertIn("[PASSED]", ok.stdout)

        bad = run_py(HIG_CHECKER, "contrast", "#8E8E93", "#FFFFFF")
        self.assertEqual(bad.returncode, 1)
        self.assertIn("[FAILED]", bad.stdout)

        large_ok = run_py(HIG_CHECKER, "contrast", "#86868B", "#FFFFFF", "--large")
        self.assertEqual(large_ok.returncode, 0)
        self.assertIn("[PASSED]", large_ok.stdout)

    def test_contrast_invalid_hex(self) -> None:
        self.assertEqual(run_py(HIG_CHECKER, "contrast", "not-a-hex", "#FFFFFF").returncode, 2)

    def test_target_thresholds(self) -> None:
        self.assertEqual(run_py(HIG_CHECKER, "target", "44", "44").returncode, 0)
        self.assertEqual(run_py(HIG_CHECKER, "target", "32", "44").returncode, 1)
        self.assertEqual(run_py(HIG_CHECKER, "target", "40", "40", "--min", "40").returncode, 0)
        self.assertEqual(run_py(HIG_CHECKER, "target", "44", "44", "--min", "48").returncode, 1)

    def test_concentric_radius(self) -> None:
        calc = run_py(HIG_CHECKER, "concentric", "12", "8")
        self.assertEqual(calc.returncode, 0)
        self.assertIn("20px", calc.stdout)

        self.assertEqual(run_py(HIG_CHECKER, "concentric", "12", "8", "--outer", "20").returncode, 0)
        self.assertEqual(run_py(HIG_CHECKER, "concentric", "12", "8", "--outer", "12").returncode, 1)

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
            res = run_py(HIG_CHECKER, "batch", fh.name)
            self.assertEqual(res.returncode, 1)
            data = json.loads(res.stdout)
            self.assertEqual(data["score"], 70)
            self.assertEqual(len(data["violations"]), 3)


class TestAppleLint(unittest.TestCase):
    def test_dogfood_templates_and_demo_are_clean(self) -> None:
        for target in (REPO_ROOT / "templates" / "apple-tokens.css", REPO_ROOT / "demo" / "index.html"):
            res = run_py(APPLE_LINT, str(target), "--format", "json", "--fail-on", "low")
            self.assertEqual(res.returncode, 0, f"{target}: {res.stdout}\n{res.stderr}")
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

            res = run_py(APPLE_LINT, tmpdir, "--format", "json", "--fail-on", "low")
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

    def test_inline_suppression_and_no_prose_false_positive(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            ok_html = Path(tmpdir) / "ok.html"
            ok_html.write_text(
                '<p class="lede">Avoid ease-in animations in UI.</p>\n<div class="puck puck--ease-in"></div>\n',
                encoding="utf-8",
            )
            res = run_py(APPLE_LINT, str(ok_html), "--format", "json", "--fail-on", "low")
            self.assertEqual(res.returncode, 0, res.stdout)


class TestSwiftUILint(unittest.TestCase):
    def test_dogfood_all_swift_templates_are_clean(self) -> None:
        res = run_py(SWIFTUI_LINT, str(REPO_ROOT / "templates"), "--format", "json", "--fail-on", "low")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        data = json.loads(res.stdout)
        self.assertGreaterEqual(data["files_scanned"], 2)
        self.assertEqual(data["findings_count"], 0, data["findings"])

    def test_catches_swiftui_violations(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            bad = Path(tmpdir) / "BadView.swift"
            bad.write_text(
                "\n".join(
                    [
                        "import SwiftUI",
                        "struct BadView: View {",
                        "  var body: some View {",
                        "    let w = UIScreen.main.bounds.width",
                        '    Text("Hi").foregroundColor(.red).font(.system(size: 14)).font(.caption2).animation(.default)',
                        '    Button(action: {}) { Image(systemName: "plus") }.frame(width: 28, height: 28)',
                        "  }",
                        "}",
                    ]
                ),
                encoding="utf-8",
            )
            res = run_py(SWIFTUI_LINT, str(bad), "--format", "json", "--fail-on", "low")
            self.assertEqual(res.returncode, 1)
            data = json.loads(res.stdout)
            rules = {item["rule"] for item in data["findings"]}
            expected = {
                "no-uiscreen-main",
                "no-deprecated-foreground-color",
                "no-fixed-font-size",
                "no-caption2",
                "no-implicit-animation",
                "no-unlabeled-icon-button",
                "no-small-fixed-target",
            }
            self.assertTrue(expected.issubset(rules), f"Missing rules: {expected - rules}")


class TestGenerateTokensAndHook(unittest.TestCase):
    def test_generates_compliant_tokens_and_auto_fixes_low_contrast(self) -> None:
        res = run_py(GEN_TOKENS, "--accent", "#38BDF8", "--format", "json", "--auto-fix")
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertTrue(data["auto_adjusted"])
        self.assertGreaterEqual(data["verified_ratios"]["white_on_brand_action"], 4.5)
        self.assertGreaterEqual(data["verified_ratios"]["dark_link_on_dark_surface"], 4.5)

        for fmt in ("css", "tailwind", "swift"):
            out = run_py(GEN_TOKENS, "--accent", "#047857", "--format", fmt)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertTrue(len(out.stdout.strip()) > 40)

    def test_post_edit_hook_detects_violation_on_edited_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            bad = Path(tmpdir) / "bad.css"
            bad.write_text(".x { transition: all 300ms ease-in; }\n", encoding="utf-8")
            payload = json.dumps({"tool_input": {"file_path": str(bad)}})
            advisory = run_py(POST_EDIT_HOOK, stdin_text=payload)
            self.assertEqual(advisory.returncode, 0)
            self.assertIn("no-transition-all", advisory.stdout)

            strict = run_py(POST_EDIT_HOOK, "--strict", stdin_text=payload)
            self.assertEqual(strict.returncode, 1)


class TestNpxInstallerCLI(unittest.TestCase):
    def test_cli_project_cursor_templates_and_hook(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        with tempfile.TemporaryDirectory() as tmpdir:
            res_proj = subprocess.run(
                [node, str(CLI_MJS), "--project", "--with-hook"],
                cwd=tmpdir,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_proj.returncode, 0, res_proj.stdout + res_proj.stderr)
            self.assertTrue((Path(tmpdir) / ".agents" / "skills" / "apple-craft" / "SKILL.md").exists())
            hook_cfg = json.loads((Path(tmpdir) / ".claude" / "settings.local.json").read_text(encoding="utf-8"))
            self.assertIn("post_edit_hook.py", json.dumps(hook_cfg))

            res_cursor = subprocess.run(
                [node, str(CLI_MJS), "--agent", "cursor"],
                cwd=tmpdir,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_cursor.returncode, 0, res_cursor.stdout + res_cursor.stderr)
            self.assertTrue((Path(tmpdir) / ".cursor" / "rules" / "apple-craft.mdc").exists())

            res_tpl = subprocess.run(
                [node, str(CLI_MJS), "--templates", "design"],
                cwd=tmpdir,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_tpl.returncode, 0, res_tpl.stdout + res_tpl.stderr)
            self.assertTrue((Path(tmpdir) / "design" / "AppleMacScene.swift").exists())
            self.assertTrue((Path(tmpdir) / "design" / "AppleMotion.kt").exists())


class TestLiveBrowserAudit(unittest.TestCase):
    def test_live_audit_scores_demo_100_and_flags_baseline(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        demo_res = subprocess.run(
            [node, str(APPLE_AUDIT), str(REPO_ROOT / "demo" / "index.html"), "--format", "json", "--fail-under", "95"],
            capture_output=True,
            text=True,
            check=False,
        )
        if demo_res.returncode == 2 and "Could not find Chrome" in demo_res.stderr:
            self.skipTest("Chrome/Chromium not available in environment")
        self.assertEqual(demo_res.returncode, 0, demo_res.stdout + demo_res.stderr)
        demo_data = json.loads(demo_res.stdout)
        self.assertEqual(demo_data["score"], 100, demo_data["findings"])

        base_res = subprocess.run(
            [node, str(APPLE_AUDIT), str(REPO_ROOT / "evals" / "fixtures" / "01-landing-baseline.html"), "--format", "json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(base_res.returncode, 0, base_res.stderr)
        base_data = json.loads(base_res.stdout)
        self.assertLess(base_data["score"], 50)
        self.assertGreater(len(base_data["findings"]), 0)


class TestSkillMetadataJsonAndLinks(unittest.TestCase):
    def test_skill_frontmatter_and_json_manifests(self) -> None:
        text = (REPO_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        self.assertIn("name: apple-craft\n", text)
        self.assertIn("description:", text)

        for json_file in (
            REPO_ROOT / "package.json",
            REPO_ROOT / "templates" / "apple-tokens.tokens.json",
            REPO_ROOT / ".claude-plugin" / "plugin.json",
            REPO_ROOT / ".claude-plugin" / "marketplace.json",
            REPO_ROOT / "evals" / "results.json",
        ):
            data = json.loads(json_file.read_text(encoding="utf-8"))
            self.assertIsInstance(data, dict)

    def test_internal_markdown_links_resolve(self) -> None:
        md_files = [
            REPO_ROOT / "SKILL.md",
            REPO_ROOT / "README.md",
            REPO_ROOT / "CONTRIBUTING.md",
            REPO_ROOT / "evals" / "README.md",
            *sorted((REPO_ROOT / "references").glob("*.md")),
        ]
        link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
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

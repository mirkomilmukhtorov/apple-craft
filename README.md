# apple-craft

A unified, progressive-disclosure Agent Skill, drop-in template kit, and automated craft linter for building calm, physical, Apple-grade interfaces across **Web (CSS, React/Next.js, Tailwind)**, **native Apple platforms (iOS, macOS, visionOS, watchOS, SwiftUI, Liquid Glass, folding displays)**, and **cross-platform Android (Jetpack Compose)**.

Designed for AI coding agents (**Antigravity**, **Claude Code**, **OpenAI Codex**, **Gemini CLI**, and any `SKILL.md`-compatible agent) so projects keep their own brand identity on top of an Apple-caliber structural, motion, and accessibility foundation.

## Repository Structure

```text
apple-craft/
├── SKILL.md                              # Master playbook, anti-slop ban list, quick reference, progressive routing
├── references/
│   ├── web-apple-store.md                # Surface bands, dark-mode elevation ladder, oklch shadows, typography, micro-copy, icons
│   ├── motion-physics.md                 # Official apple.com curves, WWDC springs (Web/SwiftUI/Compose), scroll & view transitions, haptics
│   ├── components-web.md                 # Sticky localnav, search pill, snap shelf, draggable bottom sheet, bento, inset group, switch, stepper, swatches, tabnav, accordion, rolling number, chips
│   ├── before-after-cookbook.md          # 10 side-by-side anti-slop Before -> After transformations
│   ├── native-apple-and-mobile.md        # Apple HIG, Liquid Glass (GlassEffectContainer), SF Symbols, .sensoryFeedback, macOS shortcuts, Live Activities, folding displays, Compose parity
│   └── audit-and-sources.md              # Pre-ship checklist, automated script docs, review table format, brand pairing, WWDC/HIG links
├── templates/
│   ├── apple-tokens.css                  # Drop-in CSS tokens (light + dark ladder, bands, curves, shadows, frosted chrome, shelves)
│   ├── apple-motion.ts                   # Drop-in TypeScript curves, WWDC springs, projectMomentum(), rubberband(), gesture helpers
│   └── AppleTheme.swift                  # Drop-in SwiftUI AppleMotion, adaptive colors, TypeScale, tactile ButtonStyles
├── scripts/
│   ├── hig_checker.py                    # Zero-dependency Python 3 WCAG contrast, tap-target, concentric-radius & batch checker
│   └── apple_lint.py                     # Zero-dependency Python 3 static anti-slop & motion linter for CSS/SCSS/TSX/JSX/HTML
├── tests/
│   └── test_scripts.py                   # Automated unittest suite covering both scripts, template dogfooding, frontmatter & links
└── .github/workflows/ci.yml              # GitHub Actions CI running tests and self-lint on push/PR
```

## Highlights

- **Apple Store Web & True Dark Mode:** Alternating `#ffffff` / `#f5f5f7` light bands, elevated dark-mode ladder (`#000000` → `#1c1c1e` → `#2c2c2e`), layered transparent `oklch` shadows, pure-neutral image outlines, concentric corners (`outer = inner + padding`), Apple micro-copy discipline, and frosted chrome with `prefers-reduced-transparency` / `prefers-contrast` fallbacks.
- **Official Curves, WWDC Springs & Modern Transitions:** Verified `apple.com` cubic-bezier curves (`--ease-apple-out`, `decel`, `curtain`, `drawer`), critically damped springs (`bounce: 0` / `dampingFraction: 1`) across Web, SwiftUI, and Jetpack Compose, WWDC momentum projection & rubber-banding, progressive CSS scroll-driven reveals, View Transitions API, and haptic `.sensoryFeedback` mapping.
- **Signature Component Blueprints + Before/After Cookbook:** Copy-paste recipes for sticky product sub-navs, horizontal snap shelves, pointer-captured draggable bottom sheets, quiet `+` feature modals, tactile switches, quantity steppers, color swatches, `.tabnav` segmented pills, hairline accordions, and 10 side-by-side anti-slop transformations.
- **Native Apple HIG & Liquid Glass:** Concrete iOS 26/27 SwiftUI Liquid Glass (`GlassEffectContainer`, `.glassEffectID`), SF Symbols rendering & transitions, macOS `NavigationSplitView` + keyboard shortcuts, iOS Live Activities & privacy curtains, folding/resizable window adaptation, and `xcrun simctl` verification.
- **Drop-In Starter Templates & Automated Linters:** Copy `templates/` directly into any project, validate contrast/targets/radii with `scripts/hig_checker.py`, and statically catch `transition: all`, `ease-in`, `scale(0)`, un-gated hover transforms, missing `prefers-reduced-motion`, `<div onClick>`, and stripped focus outlines with `scripts/apple_lint.py`.

## Installation

### Option 1: Skills CLI (`npx skills`)

```bash
npx skills add <owner>/apple-craft
```

### Option 2: Global agent directory (Antigravity, Claude Code, Codex, Gemini CLI)

```bash
# Shared / Codex / Gemini CLI
git clone <repo-url> ~/.agents/skills/apple-craft

# Claude Code
git clone <repo-url> ~/.claude/skills/apple-craft

# Antigravity
git clone <repo-url> ~/.gemini/config/skills/apple-craft
```

### Option 3: Project-scoped (checked into a repo)

```bash
git clone <repo-url> .agents/skills/apple-craft
```

## Automated Tools Usage

### `scripts/hig_checker.py`

```bash
# Check body text contrast (minimum 4.5:1)
python3 scripts/hig_checker.py contrast "#5A5A5F" "#F5F5F7"

# Check large text or UI control boundary contrast (minimum 3.0:1)
python3 scripts/hig_checker.py contrast "#86868B" "#FFFFFF" --large

# Check touch target size (default 44x44; use --min 48 for Android or --min 40 for dense desktop)
python3 scripts/hig_checker.py target 44 44

# Compute or validate concentric border radius (outer = inner + padding)
python3 scripts/hig_checker.py concentric 12 8
python3 scripts/hig_checker.py concentric 12 8 --outer 20

# Batch JSON scorecard (100 base score, -10 per violation)
python3 scripts/hig_checker.py batch audit.json
```

### `scripts/apple_lint.py`

```bash
# Lint CSS/SCSS/TSX/JSX/HTML files (markdown table output)
python3 scripts/apple_lint.py src/

# JSON output for CI pipelines
python3 scripts/apple_lint.py src/ --format json --fail-on medium
```

Suppress an intentional exception on the preceding line with `/* apple-lint-disable-next-line <rule-id> */` or `// apple-lint-disable-next-line <rule-id>`.

## Running Tests Locally

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).

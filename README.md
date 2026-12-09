# apple-craft

[![CI](https://github.com/mirkomilmukhtorov/apple-craft/actions/workflows/ci.yml/badge.svg)](https://github.com/mirkomilmukhtorov/apple-craft/actions/workflows/ci.yml)
[![Interactive Demo](https://img.shields.io/badge/demo-live%20showcase-0071e3)](https://mirkomilmukhtorov.github.io/apple-craft/)
[![License: MIT](https://img.shields.io/badge/license-MIT-1d1d1f.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0-047857.svg)](package.json)

**A unified, progressive-disclosure Agent Skill, drop-in template kit, and automated HIG/anti-slop linter for building calm, physical, Apple-grade interfaces across Web, iOS/macOS, and Android.**

Works out of the box with **Antigravity**, **Claude Code**, **OpenAI Codex**, **Gemini CLI**, and **Cursor** — keeping each project's own brand palette on top of an Apple-caliber structural, motion, and accessibility foundation.

**[Try the Live Interactive Showcase →](https://mirkomilmukhtorov.github.io/apple-craft/)**

---

## Visual Preview

| Light Mode (Apple Store Surface Rhythm) | True Dark Mode (`#000000` → `#1c1c1e` → `#2c2c2e`) |
| :---: | :---: |
| ![apple-craft Light Mode preview](assets/preview-light.png) | ![apple-craft Dark Mode preview](assets/preview-dark.png) |

### Before vs. After (Same Prompt)

![Before generic template vs After apple-craft](assets/before-after.png)

---

## Quick Install (`npx`)

### Option 1: Direct zero-dependency `npx` installer (auto-detects installed agents)

```bash
npx github:mirkomilmukhtorov/apple-craft
```

Target a specific agent, project directory, or copy starter templates directly into your codebase:

```bash
# Specific agent
npx github:mirkomilmukhtorov/apple-craft --agent claude
npx github:mirkomilmukhtorov/apple-craft --agent antigravity
npx github:mirkomilmukhtorov/apple-craft --agent codex
npx github:mirkomilmukhtorov/apple-craft --agent cursor       # writes .cursor/rules/apple-craft.mdc
npx github:mirkomilmukhtorov/apple-craft --agent all

# Project-scoped (.agents/skills/apple-craft)
npx github:mirkomilmukhtorov/apple-craft --project

# Copy drop-in CSS, TS, SwiftUI & W3C JSON templates directly into your app
npx github:mirkomilmukhtorov/apple-craft --templates ./src/design
```

### Option 2: Vercel `skills` CLI (`skills.sh`)

```bash
npx skills add mirkomilmukhtorov/apple-craft
```

### Option 3: Claude Code Plugin Marketplace

```text
/plugin marketplace add mirkomilmukhtorov/apple-craft
/plugin install apple-craft@apple-craft-marketplace
```

### Option 4: Manual `git clone`

```bash
git clone https://github.com/mirkomilmukhtorov/apple-craft.git ~/.agents/skills/apple-craft
```

---

## What's Inside

```text
apple-craft/
├── SKILL.md                              # Master playbook, anti-slop ban list, quick reference, progressive routing
├── bin/
│   └── cli.mjs                           # Zero-dependency Node 18+ npx installer (auto-detect, --agent, --project, --templates)
├── references/
│   ├── web-apple-store.md                # Surface bands, dark elevation ladder, oklch shadows, typography, micro-copy, icons
│   ├── motion-physics.md                 # Official apple.com curves, WWDC springs (Web/SwiftUI/Compose), scroll & view transitions, haptics
│   ├── components-web.md                 # Sticky localnav, search pill, snap shelf, draggable bottom sheet, bento, switch, stepper, swatches, tabnav, accordion
│   ├── before-after-cookbook.md          # 10 side-by-side anti-slop Before -> After transformations
│   ├── native-apple-and-mobile.md        # Apple HIG, Liquid Glass (GlassEffectContainer), SF Symbols, .sensoryFeedback, macOS shortcuts, Live Activities, folding displays
│   └── audit-and-sources.md              # Pre-ship checklist, automated script docs, review table format, brand pairing, WWDC/HIG links
├── templates/
│   ├── apple-tokens.css                  # Drop-in CSS tokens (light + dark ladder, bands, curves, shadows, frosted chrome, shelves)
│   ├── apple-motion.ts                   # Drop-in TypeScript curves, WWDC springs, projectMomentum(), rubberband(), gesture helpers
│   ├── AppleTheme.swift                  # Drop-in SwiftUI AppleMotion, adaptive colors, TypeScale, tactile ButtonStyles
│   └── apple-tokens.tokens.json          # W3C DTCG Design Tokens JSON (Figma Variables / Style Dictionary / Tailwind v4)
├── scripts/
│   ├── hig_checker.py                    # Zero-dep Python 3 WCAG contrast, 44pt tap-target, concentric-radius & batch checker
│   ├── apple_lint.py                     # Zero-dep Python 3 static anti-slop & motion linter (CSS/SCSS/TSX/JSX/HTML)
│   ├── swiftui_lint.py                   # Zero-dep Python 3 static HIG & SwiftUI linter (.swift)
│   └── generate_tokens.py                # Zero-dep Python 3 brand accent token generator (CSS, Tailwind v4, SwiftUI, JSON)
├── demo/
│   └── index.html                        # Zero-dependency live interactive showcase (deployed to GitHub Pages)
└── tests/
    └── test_scripts.py                   # Automated unittest suite covering all CLIs, npx installer, dogfooding, frontmatter & links
```

---

## Automated Verification & Generator Tools

Every script uses Python 3 standard library only (zero `pip install` needed):

```bash
# 1. Contrast, tap targets, concentric radii & JSON scorecards
python3 scripts/hig_checker.py contrast "#5A5A5F" "#F5F5F7"
python3 scripts/hig_checker.py contrast "#86868B" "#FFFFFF" --large
python3 scripts/hig_checker.py target 44 44
python3 scripts/hig_checker.py concentric 12 8 --outer 20
python3 scripts/hig_checker.py batch audit.json

# 2. Static Web anti-slop & motion linter (table or JSON CI output)
python3 scripts/apple_lint.py src/ --fail-on medium
python3 scripts/apple_lint.py src/ --format json --fail-on high

# 3. Static SwiftUI HIG linter
python3 scripts/swiftui_lint.py ios/ --fail-on medium

# 4. Pair your brand accent hex with WCAG-verified light & dark tokens
python3 scripts/generate_tokens.py --accent "#047857" --format css --auto-fix
python3 scripts/generate_tokens.py --accent "#047857" --format tailwind --auto-fix
python3 scripts/generate_tokens.py --accent "#047857" --format swift --auto-fix
```

Inline suppressions: `/* apple-lint-disable-next-line <rule> */` (CSS/JS) and `// swiftui-lint-disable-next-line <rule>` (Swift).

---

## Contributing & Tests

See [CONTRIBUTING.md](CONTRIBUTING.md). Run the full verification suite locally:

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).

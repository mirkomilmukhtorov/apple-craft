# apple-craft

[![CI](https://github.com/mirkomilmukhtorov/apple-craft/actions/workflows/ci.yml/badge.svg)](https://github.com/mirkomilmukhtorov/apple-craft/actions/workflows/ci.yml)
[![Interactive Demo](https://img.shields.io/badge/demo-live%20showcase-0071e3)](https://mirkomilmukhtorov.github.io/apple-craft/)
[![License: MIT](https://img.shields.io/badge/license-MIT-1d1d1f.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0-047857.svg)](package.json)

**A unified, progressive-disclosure Agent Skill, live headless-Chrome DOM auditor, cross-platform template kit, and automated HIG/anti-slop linter for building calm, physical, Apple-grade interfaces across Web, iOS, macOS, and Android.**

Works out of the box with **Antigravity**, **Claude Code**, **OpenAI Codex**, **Gemini CLI**, and **Cursor** — keeping each project's own brand palette on top of an Apple-caliber structural, motion, and accessibility foundation.

**[Try the Live Interactive Showcase →](https://mirkomilmukhtorov.github.io/apple-craft/)**

---

## Visual Preview

| Light Mode (Apple Store Surface Rhythm) | True Dark Mode (`#000000` → `#1c1c1e` → `#2c2c2e`) |
| :---: | :---: |
| ![apple-craft Light Mode preview](assets/preview-light.png) | ![apple-craft Dark Mode preview](assets/preview-dark.png) |

### Before vs. After (Same Prompt)

![Before generic template vs After apple-craft](assets/before-after.png)

### Reproducible Benchmark (`node evals/run_eval.mjs`)

Measured live via both static linting (`scripts/apple_lint.py`) and headless-Chrome rendered DOM inspection (`scripts/apple_audit.mjs` across `1440×900` desktop, `390×844` touch mobile, and `prefers-reduced-motion`). See [evals/README.md](evals/README.md).

| Benchmark Surface | Baseline Score | Baseline Issues (Lint + Live DOM) | `apple-craft` Score | `apple-craft` Issues |
| --- | :---: | :---: | :---: | :---: |
| SaaS Landing Hero & Feature Strip | **0/100** | `4` + `19` | **100/100** | `0` + `0` |
| Account Settings & Preferences | **0/100** | `3` + `14` | **100/100** | `0` + `0` |
| Product Detail (Swatches & Stepper) | **0/100** | `3` + `20` | **100/100** | `0` + `0` |

---

## Quick Install (`npx`)

### Option 1: Direct zero-dependency `npx` installer (auto-detects installed agents)

```bash
npx github:mirkomilmukhtorov/apple-craft
```

Target a specific agent, enable automatic post-edit linting (`--with-hook`), install per-project, or copy starter templates directly into your app:

```bash
# Specific agent
npx github:mirkomilmukhtorov/apple-craft --agent claude --with-hook
npx github:mirkomilmukhtorov/apple-craft --agent antigravity
npx github:mirkomilmukhtorov/apple-craft --agent codex
npx github:mirkomilmukhtorov/apple-craft --agent cursor       # writes .cursor/rules/apple-craft.mdc
npx github:mirkomilmukhtorov/apple-craft --agent all

# Project-scoped (.agents/skills/apple-craft + optional PostToolUse lint hook)
npx github:mirkomilmukhtorov/apple-craft --project --with-hook

# Copy drop-in CSS, TS, iOS/macOS SwiftUI, Android Compose & W3C JSON templates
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

---

## What's Inside

```text
apple-craft/
├── SKILL.md                              # Master playbook, 6 operational modes, anti-slop bans, progressive routing
├── bin/
│   └── cli.mjs                           # Zero-dep Node 18+ npx installer (--agent, --project, --templates, --with-hook)
├── references/
│   ├── modes.md                          # Focused playbooks: build, distill, polish, animate, audit, native
│   ├── web-apple-store.md                # Live-verified 96px->12px SF typography scale, 1680/1260/980px grids, radii, dark ladder, blur tiers, micro-copy
│   ├── motion-physics.md                 # Official apple.com curves, WWDC springs (Web/SwiftUI/Compose), scroll & view transitions, haptics
│   ├── interaction-recipes.md            # 7 deep recipes: clip-path tabs, origin popovers, instant tooltips, stacked toasts, scaling drawer, hold-to-confirm, velocity interruption
│   ├── components-web.md                 # Sticky localnav, search pill, snap shelf, floating progress-dot gallery pill, sticky configurator, draggable sheet, bento, switch, stepper, tabnav, directory footer
│   ├── before-after-cookbook.md          # 10 side-by-side anti-slop Before -> After transformations
│   ├── native-apple-and-mobile.md        # Apple HIG, Liquid Glass (GlassEffectContainer), SF Symbols, .sensoryFeedback, macOS shortcuts, Live Activities, folding displays
│   └── audit-and-sources.md              # Pre-ship checklist, automated CLI docs, review table format, brand pairing, WWDC/HIG links
├── templates/
│   ├── apple-tokens.css                  # Drop-in CSS tokens (light + dark ladder, bands, curves, shadows, frosted chrome, shelves)
│   ├── apple-motion.ts                   # Drop-in TypeScript curves, WWDC springs, projectMomentum(), rubberband(), gesture helpers
│   ├── AppleTheme.swift                  # Drop-in iOS SwiftUI AppleMotion, adaptive colors, TypeScale, tactile ButtonStyles
│   ├── AppleMacScene.swift               # Drop-in macOS SwiftUI NavigationSplitView, Settings scene, standard Command shortcuts
│   ├── AppleMotion.kt                    # Drop-in Android Jetpack Compose AppleMotion, reduced-motion, applePressable(), 48dp metrics
│   └── apple-tokens.tokens.json          # W3C DTCG Design Tokens JSON (Figma Variables / Style Dictionary / Tailwind v4)
├── scripts/
│   ├── apple_audit.mjs                   # Zero-dep live headless-Chrome CDP auditor (real contrast, 44px targets, concentric radii, overflow, screenshots, 0-100 score)
│   ├── apple_lint.py                     # Zero-dep static Web anti-slop & motion linter (CSS/SCSS/TSX/JSX/HTML/Vue/Svelte)
│   ├── swiftui_lint.py                   # Zero-dep static SwiftUI HIG linter (.swift)
│   ├── hig_checker.py                    # Zero-dep WCAG contrast, 44pt target, concentric-radius & batch scorecard CLI
│   ├── generate_tokens.py                # Zero-dep brand accent token generator (CSS, Tailwind v4, SwiftUI, JSON)
│   └── post_edit_hook.py                 # Lightweight PostToolUse hook running apple_lint / swiftui_lint on edited UI files
├── evals/                                # Reproducible Baseline vs apple-craft benchmark fixtures & runner
├── demo/
│   └── index.html                        # Zero-dependency live interactive showcase (deployed to GitHub Pages, 100/100 live score)
└── tests/
    └── test_scripts.py                   # Automated unittest suite covering all CLIs, live Chrome audit, hooks, dogfooding & links
```

---

## Automated Auditing & Token CLIs (Zero Dependencies)

```bash
# 1. Live rendered-DOM Chrome DevTools audit (1440x900 desktop + 390x844 mobile + reduced-motion)
node scripts/apple_audit.mjs http://localhost:3000 --fail-under 90 --screenshots ./audit-shots
node scripts/apple_audit.mjs demo/index.html --format json

# 2. Static Web & SwiftUI linters
python3 scripts/apple_lint.py src/ --fail-on medium
python3 scripts/swiftui_lint.py ios/ --fail-on medium

# 3. Contrast, tap targets & concentric radius math
python3 scripts/hig_checker.py contrast "#5A5A5F" "#F5F5F7"
python3 scripts/hig_checker.py concentric 12 8 --outer 20

# 4. Pair any brand hex with WCAG-verified light & dark tokens
python3 scripts/generate_tokens.py --accent "#047857" --format css --auto-fix
python3 scripts/generate_tokens.py --accent "#047857" --format tailwind --auto-fix
python3 scripts/generate_tokens.py --accent "#047857" --format swift --auto-fix
```

Inline suppressions: `/* apple-lint-disable-next-line <rule> */` (CSS/JS) and `// swiftui-lint-disable-next-line <rule>` (Swift).

---

## Contributing & Tests

See [CONTRIBUTING.md](CONTRIBUTING.md). Run the full verification suite and benchmark locally:

```bash
python3 -m unittest discover -s tests -v
node evals/run_eval.mjs
```

## License

MIT — see [LICENSE](LICENSE).

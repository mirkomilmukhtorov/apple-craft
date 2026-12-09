# apple-craft

A unified, progressive-disclosure Agent Skill for building calm, physical, Apple-grade interfaces across **Web (CSS, React/Next.js, Tailwind)**, **native Apple platforms (iOS, macOS, visionOS, watchOS, SwiftUI, Liquid Glass, folding displays)**, and **cross-platform Android (Jetpack Compose)**.

Designed for AI coding agents (**Antigravity**, **Claude Code**, **OpenAI Codex**, **Gemini CLI**, and any `SKILL.md`-compatible agent) so your projects keep their own brand palette on top of an Apple-caliber structural, motion, and accessibility foundation.

## What's Inside

```text
apple-craft/
├── SKILL.md                              # Core house rules, anti-slop bans, quick reference, progressive routing
├── references/
│   ├── web-apple-store.md                # Surface bands (#ffffff/#f5f5f7), oklch shadows, concentric radii, typography, icons, dark mode
│   ├── motion-physics.md                 # Official apple.com curves, WWDC critically damped springs (Web/SwiftUI/Compose), momentum projection, rubber-banding
│   ├── components-web.md                 # Reusable CSS & React/Tailwind blueprints (search pill, hardware card, bento, inset group, tabnav, accordion, rolling number, chips, scroll reveal)
│   ├── native-apple-and-mobile.md        # Apple HIG, Liquid Glass, SwiftUI (iOS 26/27 & resizable/folding displays), Compose parity, Simulator QA
│   └── audit-and-sources.md              # Pre-ship checklist, Before/After review table, brand-pairing guide, WWDC/HIG reference links
└── scripts/
    └── hig_checker.py                    # Zero-dependency Python 3 WCAG contrast & 44×44pt tap-target checker
```

## Highlights

- **Apple Store Web Architecture:** Full-bleed alternating `#ffffff` / `#f5f5f7` surface rhythm, layered transparent `oklch` shadows, crisp dark-mode rings, pure-neutral image outlines, concentric corner radii (`outer = inner + padding`), and frosted chrome with `prefers-reduced-transparency` / `prefers-contrast` fallbacks.
- **Official Curves & WWDC Springs:** Verified `apple.com` cubic-bezier curves (`--ease-apple-out`, `decel`, `curtain`, `drawer`), critically damped springs (`bounce: 0` / `dampingFraction: 1`) across Web, SwiftUI, and Jetpack Compose, plus Apple's exponential-decay momentum projection and rubber-banding formulas.
- **Anti-Slop Craft Floor:** Bans nested cards, eyebrow kickers, gradient blobs, `scale(0)` entrances, `ease-in` UI transitions, `transition: all`, un-gated touch hovers, and inaccessible `<div onClick>` patterns.
- **Native Apple HIG & Liquid Glass:** Covers iOS 26/27, Liquid Glass materials and vibrancy, Dynamic Type, 44pt targets, `ConcentricRectangle`, `safeAreaBar`, size-class resizability for iPad and folding displays, and `xcrun simctl` Simulator verification.
- **Executable Compliance Checker:** Includes a stdlib Python 3 CLI for WCAG contrast ratios (`4.5:1` body, `3.0:1` large/UI) and tap targets (`44×44` default, customizable via `--min`).

## Installation

### Option 1: Skills CLI (`npx skills`)

```bash
npx skills add <owner>/apple-craft
```

### Option 2: Global agent directory (Antigravity, Claude Code, Codex, Gemini CLI)

Clone directly into your global skills folder:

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

## Quantitative Checker Usage

```bash
# Check body text contrast (minimum 4.5:1)
python3 scripts/hig_checker.py contrast "#5A5A5F" "#F5F5F7"

# Check large text or UI control boundary contrast (minimum 3.0:1)
python3 scripts/hig_checker.py contrast "#86868B" "#FFFFFF" --large

# Check touch target size (default minimum 44x44; use --min 48 for Android or --min 40 for dense desktop)
python3 scripts/hig_checker.py target 44 44

# Batch JSON scorecard (100 base score, -10 per violation)
python3 scripts/hig_checker.py batch audit.json
```

## License

MIT — see [LICENSE](LICENSE).

---
name: apple-craft
description: >-
  Unified Apple-grade design and engineering skill for websites, web apps, and native iOS, macOS, and Android apps.
  Combines Apple WWDC fluid interfaces, official apple.com easing curves and critically damped springs, Apple Store web
  surface rhythm, Liquid Glass and Apple HIG (iOS 26/27 and folding displays), design-engineering micro-craft, anti-slop
  rules, reusable component blueprints, starter templates, and automated contrast/CSS/SwiftUI lint & token verification.
  Use whenever designing, building, redesigning, animating, polishing, or auditing any website, web app, design system,
  React/Next.js UI, SwiftUI/iOS app, or cross-platform mobile interface unless another visual direction is specified.
---

# Apple Craft — Unified Design & Engineering Skill

Build software that feels calm, physical, intentional, and unmistakably Apple-grade across Web, iOS/macOS, and Android.
This skill unifies Apple WWDC design principles, official `apple.com` motion curves and surface grammar, Liquid Glass / HIG,
design-engineering micro-craft, reusable component blueprints, drop-in starter templates, and automated compliance tooling—while
keeping **brand palette and voice separate** so every project keeps its own identity on top of an Apple-caliber foundation.

## Before Writing UI Code

1. **Identify the surface mode** so ambition matches purpose:
   - **Persuade** (landing pages, product marketing, pricing): alternating editorial bands, generous air, one clear action, real imagery.
   - **Operate** (apps, dashboards, checkout, settings, editors): scanability, predictable hierarchy, hairline grouping, minimal motion.
   - **Read** (docs, guides, changelogs): `65–75ch` measure, clean typographic hierarchy, calm contrast.
   - **Experience** (showcases, portfolios): artifact leads from the first viewport; chrome recedes.
2. **Lock the brand accent separately from the Apple neutral ground:**
   - Adopt the Apple neutral architecture (`#ffffff` / `#f5f5f7` light bands; `#000000` → `#1c1c1e` → `#2c2c2e` dark elevation ladder; `#f2f2f5` controls; `#e8e8ec` hairlines; pure-neutral `oklch` shadows and image outlines), then pair it with **one primary brand action color** via `scripts/generate_tokens.py --accent "<hex>" --auto-fix`.
3. **Load only the reference files or drop-in templates needed for the task** (progressive disclosure):

| Need | File |
| --- | --- |
| Web palette, bands, dark elevation ladder, shadows, typography, micro-copy, icons | [references/web-apple-store.md](references/web-apple-store.md) |
| Official `apple.com` curves, WWDC springs (Web + SwiftUI + Compose), scroll/view transitions, haptics, gesture math | [references/motion-physics.md](references/motion-physics.md) |
| Web component blueprints (sticky localnav, search pill, snap shelf, draggable bottom sheet, cards, bento, inset group, switch, stepper, swatches, tabnav, accordion, rolling number, chips) | [references/components-web.md](references/components-web.md) |
| Side-by-side anti-slop transformations (10 Before → After diffs) | [references/before-after-cookbook.md](references/before-after-cookbook.md) |
| Native HIG, Liquid Glass (`GlassEffectContainer`), SF Symbols, `.sensoryFeedback`, macOS shortcuts, Live Activities, folding displays, Compose parity | [references/native-apple-and-mobile.md](references/native-apple-and-mobile.md) |
| Full audit checklist, CLI tool guides (`hig_checker`, `apple_lint`, `swiftui_lint`, `generate_tokens`), review table, brand pairing, WWDC/HIG URLs | [references/audit-and-sources.md](references/audit-and-sources.md) |
| Drop-in starter templates (CSS, TS, SwiftUI, W3C DTCG JSON) | [templates/apple-tokens.css](templates/apple-tokens.css) · [templates/apple-motion.ts](templates/apple-motion.ts) · [templates/AppleTheme.swift](templates/AppleTheme.swift) · [templates/apple-tokens.tokens.json](templates/apple-tokens.tokens.json) |

---

## Core Design Principles (The Non-Negotiables)

Rooted in Apple's *Principles of Great Design* (WWDC 2026), *Designing Fluid Interfaces* (WWDC 2018), *The Details of UI Typography* (WWDC 2020), and modern design engineering:

1. **Structure before chrome:** Group content with hairlines, spacing, and typography—not boxes inside boxes. Reserve bordered/elevated panels for functional units (buy box, checkout, settings group, dialog).
2. **Declare elevation once:** Resting cards use subtle layered transparent `oklch` shadows (light mode) or a single crisp translucent white ring on the `#000000` → `#1c1c1e` → `#2c2c2e` ladder (dark mode); dividers use `1px` borders. Floating chrome (menus, sheets, toasts, sticky bars) earns float shadows and frosted blur.
3. **One action color, calm honest copy:** One primary action color carries commits; never convey state by color alone. Use **sentence case** throughout, concrete numbers over buzzwords, and verb + object buttons. Never fabricate ratings, testimonials, customer counts, or promises.
4. **Concentric geometry & optical balance:** Nested corners obey `outerRadius = innerRadius + padding` (for `padding <= 24px`). Align icons optically (`icon-side padding = text-side - 2px`; shift play triangles `+2px`). Add pure neutral image outlines (`oklch(0 0 0 / 0.09)` light, `oklch(1 0 0 / 0.10)` dark—never tinted slate/zinc).
5. **Kill latency & stay interruptible:** Respond on pointer-down (`scale(0.96–0.97)` on press), never wait for release. Never lock out input during transitions. Use critically damped springs (`bounce: 0` / `dampingFraction: 1`) by default; add slight bounce (`~0.2` / `dampingFraction: 0.78–0.8`) **only** when a user gesture carried physical momentum.
6. **Official Apple curves & timing discipline:**
   - Default UI ease-out: `cubic-bezier(0.33, 1, 0.68, 1)` (`--ease-apple-out`).
   - Sheets & drawers: `cubic-bezier(0.32, 0.72, 0, 1)` (`--ease-apple-drawer`).
   - UI animations stay **under 300ms** (buttons 100–160ms, popovers/selects 125–250ms; modals/drawers/sheets 200–450ms; exits faster than enters). **Zero animation** on 100+/day keyboard actions.
   - Never animate from `scale(0)` (start at `scale(0.95)` + opacity, except contextual icon swaps at `0.25` + `4px` blur). Never use `ease-in` on UI entrances. Never write `transition: all`.
7. **Optical typography:** Tighten tracking on large display headings (`-0.02em` to `-0.036em`, never tighter than `-0.04em`), leave body near `0`, use `text-wrap: balance` on headings and `text-wrap: pretty` on short copy, `tabular-nums` on dynamic figures/prices, and `-webkit-font-smoothing: antialiased` on root.
8. **Accessibility & hardware respect are built-in, never bolted on:**
   - Contrast `>= 4.5:1` body text, `>= 3:1` large text & essential boundaries.
   - Hit targets `>= 44×44px` / `44×44pt` on touch (`>= 48dp` Android; `>= 40×40px` dense desktop).
   - Gate hover lifts/zooms behind `@media (hover: hover) and (pointer: fine)`.
   - Honor `prefers-reduced-motion`, `prefers-reduced-transparency`, `prefers-contrast: more`, and `forced-colors: active`.
   - Theme browser surfaces too: text selection, caret, `:focus-visible` ring, underline offset, `color-scheme`.

---

## Anti-Slop Ban List (Hard Refusals)

Never ship any of these unless the brief explicitly overrides them:
- Uppercase letter-spaced eyebrow kickers above headings (delete the eyebrow; let the heading lead).
- Nested cards inside cards, or repetitive equal-size icon-tile + title + paragraph grids.
- Dark gradient blobs, gradient text, neon glows, zero-blur offset block shadows, or glass badges over photos.
- One-sided colored accent bars down the edge of a rounded card.
- `transition: all`, `ease-in` dropdowns, `scale(0)` entrances, `transform-origin: center` on anchored popovers (modals stay centered), un-gated `:hover` transforms on touch devices, or animating parent CSS variables on drag.
- Unicode emoji standing in for icons, mismatched icon stroke weights, or straight quotes/triple dots (`...`) instead of `…`.
- `<div onClick>` instead of `<button>` / `<a>`, stripped focus outlines without replacement, blocked paste, or unlabelled icon buttons.
- On native iOS: custom web-like nav bars, disabled edge-swipe back, `UIScreen.main`, deprecated `.foregroundColor()`, hardcoded non-Dynamic-Type font sizes, stacked Liquid Glass, or glass on scrolling list rows.

---

## Quick-Reference Cheat Sheet

| Domain | Default Value / Rule |
| --- | --- |
| Light alternating grounds | `#ffffff` (`--apple-white`) and `#f5f5f7` (`--apple-band`) |
| Dark elevation ladder | `#000000` (ground) → `#1c1c1e` (surface) → `#2c2c2e` (elevated) → `#3a3a3c` (hover) |
| Subtle light controls / hairlines | `#f2f2f5` (`--apple-control`), `#e8e8ec` (`--apple-hair`), `#ececf0` (`--apple-tile`) |
| Web primary ease / drawer / curtain | `cubic-bezier(0.33, 1, 0.68, 1)` / `(0.32, 0.72, 0, 1)` / `(0.4, 0, 0.6, 1)` |
| Web WWDC springs (`motion/react`) | `{ type: "spring", duration: 0.22–0.34, bounce: 0 }` (flicks: `bounce: 0.2`) |
| SwiftUI springs | `.spring(response: 0.22–0.38, dampingFraction: 1)` (momentum: `0.42 / 0.78`) |
| Jetpack Compose springs | `spring(dampingRatio = Spring.DampingRatioNoBouncy, stiffness = Spring.StiffnessMedium)` |
| Press tactile feedback | `scale(0.96)` (range `0.96–0.97`, never `< 0.95`) over `150ms` ease-out |
| Contextual icon swap | `scale: 0.25 → 1`, `opacity: 0 → 1`, `blur(4px) → blur(0)`, spring `0.3s / bounce: 0` |
| Scroll reveal travel | `12px` desktop / `7–8px` phone, `0.985` media scale, `once`, SSR-visible default |
| Image edge outline | `1px solid oklch(0 0 0 / 0.09)` light; `oklch(1 0 0 / 0.10)` dark (`outline-offset: -1px`) |
| Minimum tap target / contrast | `44×44px` (`44×44pt` iOS, `48dp` Android) / `4.5:1` body (`3:1` large) |

---

## Automated Verification & Token Tooling (`scripts/`)

Run the bundled zero-dependency Python 3 tools (from this skill's directory):

```bash
# 1. Contrast, tap-target, concentric-radius, and batch scorecard checks
python3 scripts/hig_checker.py contrast "#5A5A5F" "#F5F5F7"
python3 scripts/hig_checker.py contrast "#86868B" "#FFFFFF" --large
python3 scripts/hig_checker.py target 44 44
python3 scripts/hig_checker.py concentric 12 8 --outer 20
python3 scripts/hig_checker.py batch audit.json

# 2. Static anti-slop & motion lint across CSS/SCSS/TSX/JSX/HTML
python3 scripts/apple_lint.py src/ --fail-on medium

# 3. Static HIG & modern SwiftUI lint across .swift files
python3 scripts/swiftui_lint.py ios/ --fail-on medium

# 4. Generate WCAG-verified CSS, Tailwind v4, SwiftUI, or JSON brand tokens
python3 scripts/generate_tokens.py --accent "#047857" --format css --auto-fix
```

Before claiming a UI change is polished:
1. Run `apple_lint.py` (web) or `swiftui_lint.py` (iOS/macOS) and `hig_checker.py` on any new color pairs, hit targets, or nested radii.
2. Inspect rendered states at real breakpoints (web: `375px` / `390px`, `768px`, `1024px`, `1440px`; iOS: Simulator Light + Dark + Large Dynamic Type via `xcrun simctl`).
3. Replay motion at **10% speed** in DevTools / slow animations to verify origin, easing, opacity/color sync, and interruptibility.
4. Walk hover, `:focus-visible`, `:active`, loading, empty, error, reduced-motion, and reduced-transparency states.
5. For formal UI reviews, report findings in the structured `| Severity | Location | Before | After | Why |` table documented in [references/audit-and-sources.md](references/audit-and-sources.md).

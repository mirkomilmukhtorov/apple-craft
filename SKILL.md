---
name: apple-craft
description: >-
  Unified Apple-grade design and engineering skill for websites, web apps, and native iOS, macOS, and Android apps.
  Combines Apple WWDC fluid interfaces, official apple.com easing curves and critically damped springs, Apple Store web
  surface rhythm, Liquid Glass and Apple HIG (iOS 26/27 and folding displays), deep gesture/interaction recipes, task
  modes (build, distill, polish, animate, audit, native), anti-slop rules, cross-platform starter templates, live
  headless-Chrome DOM auditing, and static Web/SwiftUI linting. Use whenever designing, building, redesigning, animating,
  polishing, or auditing any website, web app, design system, React/Next.js UI, SwiftUI/iOS/macOS app, or cross-platform
  mobile interface unless another visual direction is specified.
---

# Apple Craft — Unified Design & Engineering Skill

Build software that feels calm, physical, intentional, and unmistakably Apple-grade across Web, iOS/macOS, and Android.
This skill unifies Apple WWDC design principles, official `apple.com` curves and surface grammar, Liquid Glass / HIG,
deep gesture engineering, focused operational modes, cross-platform starter templates, static linters, and a zero-dependency
live Chrome DevTools DOM auditor—while keeping **brand palette and voice separate** so every project keeps its own identity.

## Before Writing UI Code

1. **Pick the task mode** (see [references/modes.md](references/modes.md)) so your pass stays sharp:
   - **`build`** (greenfield screen/page) · **`distill`** (strip AI slop → hairlines/bento/honest copy) · **`polish`** (final 10% micro-craft & optical alignment) · **`animate`** (WWDC springs, gestures, View Transitions) · **`audit`** (static lint + live Chrome DOM score) · **`native`** (SwiftUI HIG, Liquid Glass, macOS, folding displays, Compose parity).
2. **Identify the surface mode** (**Persuade**, **Operate**, **Read**, or **Experience**) and **lock the brand accent separately** from the Apple neutral ground (`scripts/generate_tokens.py --accent "<hex>" --auto-fix`).
3. **Load only the reference files or drop-in templates needed for the task** (progressive disclosure):

| Need | File |
| --- | --- |
| Task mode playbooks (`build`, `distill`, `polish`, `animate`, `audit`, `native`) | [references/modes.md](references/modes.md) |
| Web palette, bands, dark elevation ladder, shadows, typography, micro-copy, icons | [references/web-apple-store.md](references/web-apple-store.md) |
| Official `apple.com` curves, WWDC springs (Web + SwiftUI + Compose), scroll/view transitions, haptics, gesture math | [references/motion-physics.md](references/motion-physics.md) |
| 7 deep interaction recipes (clip-path tabs, origin-aware popovers, instant tooltips, stacked toasts, background-scaling drawer, hold-to-confirm, mid-flight spring interruption) | [references/interaction-recipes.md](references/interaction-recipes.md) |
| Web component blueprints (sticky localnav, search pill, snap shelf, floating progress-dot gallery pill, sticky split configurator, draggable sheet, bento, inset group, switch, stepper, swatches, tabnav, accordion, directory footer) | [references/components-web.md](references/components-web.md) |
| 10 concrete Before → After anti-slop transformations | [references/before-after-cookbook.md](references/before-after-cookbook.md) |
| Native HIG, Liquid Glass (`GlassEffectContainer`), SF Symbols, `.sensoryFeedback`, macOS shortcuts, Live Activities, folding displays, Compose parity | [references/native-apple-and-mobile.md](references/native-apple-and-mobile.md) |
| Full audit checklist, CLI tool guides, review table, brand pairing, WWDC/HIG URLs | [references/audit-and-sources.md](references/audit-and-sources.md) |
| Drop-in starter templates (CSS, TS, iOS SwiftUI, macOS SwiftUI, Android Compose, W3C DTCG JSON) | [templates/apple-tokens.css](templates/apple-tokens.css) · [templates/apple-motion.ts](templates/apple-motion.ts) · [templates/AppleTheme.swift](templates/AppleTheme.swift) · [templates/AppleMacScene.swift](templates/AppleMacScene.swift) · [templates/AppleMotion.kt](templates/AppleMotion.kt) · [templates/apple-tokens.tokens.json](templates/apple-tokens.tokens.json) |

---

## Core Design Principles (The Non-Negotiables)

1. **Structure before chrome:** Group content with hairlines, spacing, and typography—not boxes inside boxes. Reserve elevated panels for functional units (buy box, checkout, settings group, dialog).
2. **Declare elevation once:** Resting cards use layered transparent `oklch` shadows (light mode) or a single crisp translucent white ring on the `#000000` → `#1c1c1e` → `#2c2c2e` ladder (dark mode); dividers use `1px` borders. Floating chrome earns float shadows and frosted blur.
3. **One action color, calm honest copy:** One primary action color carries commits; never convey state by color alone. Use **sentence case**, concrete numbers over buzzwords, and verb + object buttons. Never fabricate ratings, testimonials, or promises.
4. **Concentric geometry & optical balance:** Nested corners obey `outerRadius = innerRadius + padding` (for `padding <= 24px`). Align icons optically (`icon-side padding = text-side - 2px`; play triangles `+2px`). Frame images with pure neutral `1px` inset outlines (`oklch(0 0 0 / 0.09)` light, `oklch(1 0 0 / 0.10)` dark).
5. **Kill latency & stay interruptible:** Respond on pointer-down (`scale(0.96–0.97)` on press), never wait for release. Never lock out input mid-transition. Use critically damped springs (`bounce: 0` / `dampingFraction: 1`) by default; add slight bounce (`~0.2` / `0.78–0.8`) **only** when a user gesture carried physical momentum.
6. **Official Apple curves & timing discipline:**
   - Default ease-out: `cubic-bezier(0.33, 1, 0.68, 1)` · Drawer/sheet: `cubic-bezier(0.32, 0.72, 0, 1)`.
   - Routine UI stays **under 300ms** (exits faster than enters); **zero animation** on 100+/day keyboard actions.
   - Never animate from `scale(0)` (start at `scale(0.95)` + opacity, except `0.25` + `4px` blur icon swaps). Never use `ease-in` on UI entrances. Never write `transition: all`.
7. **Optical typography:** Tighten display tracking (`-0.02em` to `-0.036em`, floor `-0.04em`), body near `0`, `text-wrap: balance` on headings, `text-wrap: pretty` on short copy, `tabular-nums` on dynamic figures, `-webkit-font-smoothing: antialiased` on root.
8. **Accessibility & hardware respect built-in:** Contrast `>= 4.5:1` body (`>= 3:1` large/boundaries); `>= 44×44px` touch (`44pt` iOS, `48dp` Android); hover effects behind `@media (hover: hover) and (pointer: fine)`; honor `prefers-reduced-motion`, `prefers-reduced-transparency`, `prefers-contrast: more`, and `forced-colors: active`; theme `::selection`, `caret-color`, `:focus-visible`, and `color-scheme`.

---

## Anti-Slop Ban List (Hard Refusals)

Never ship unless explicitly overridden by a brief:
- Uppercase tracked eyebrow kickers above headings.
- Nested cards inside cards, or repetitive equal-size icon-tile + title + paragraph grids.
- Dark gradient blobs, gradient text, neon glows, zero-blur block shadows, glass badges over photos, or one-sided colored stripes on rounded boxes.
- `transition: all`, `ease-in` dropdowns, `scale(0)` entrances, `transform-origin: center` on anchored popovers (modals stay centered), un-gated `:hover` transforms on touch, or animating parent CSS variables on drag.
- Unicode emoji as icons, mismatched icon strokes, straight quotes/triple dots (`...`) instead of `…`.
- `<div onClick>` instead of `<button>`/`<a>`, stripped focus outlines without replacement, blocked paste, or unlabelled icon buttons.
- Native iOS: web-like nav bars, disabled edge-swipe back, `UIScreen.main`, deprecated `.foregroundColor()`, fixed non-Dynamic-Type font sizes, stacked Liquid Glass, or glass on scrolling list rows.

---

## Automated Verification & Closed-Loop Auditing (`scripts/`)

All five tools are **zero external dependencies** (Python 3 stdlib / Node 18+ built-ins + local Chrome):

```bash
# 1. Live rendered-DOM + computed contrast/target/concentric/overflow audit (0-100 score + screenshots)
node scripts/apple_audit.mjs http://localhost:3000 --fail-under 90 --screenshots /tmp/audit

# 2. Static Web anti-slop & motion lint across CSS/SCSS/TSX/JSX/HTML
python3 scripts/apple_lint.py src/ --fail-on medium

# 3. Static SwiftUI HIG lint across .swift files
python3 scripts/swiftui_lint.py ios/ --fail-on medium

# 4. Quantitative contrast, 44pt target, concentric-radius & batch scorecard checks
python3 scripts/hig_checker.py contrast "#5A5A5F" "#F5F5F7"
python3 scripts/hig_checker.py concentric 12 8 --outer 20

# 5. Generate WCAG-verified CSS, Tailwind v4, SwiftUI, or JSON brand tokens
python3 scripts/generate_tokens.py --accent "#047857" --format css --auto-fix
```

Before claiming UI work is done:
1. Run `apple_lint.py` (web) or `swiftui_lint.py` (iOS/macOS) and **run `apple_audit.mjs`** against the live rendered page (checking desktop `1440×900`, touch mobile `390×844`, dark mode, and `prefers-reduced-motion`).
2. Replay motion at **10% speed** in DevTools / slow animations and test rapid mid-flight reversals.
3. For formal reviews, output a Verdict + Score + `| Severity | Location | Before | After | Why |` table (see [references/audit-and-sources.md](references/audit-and-sources.md)).

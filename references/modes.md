# Apple Craft Operational Modes

Choose one mode per task so attention stays sharp instead of diluting across every rule at once.

| Mode | Trigger phrases | Primary Focus | Files to Load |
| --- | --- | --- | --- |
| **`build`** | "build page", "new screen", "create UI", "scaffold" | Surface rhythm, brand pairing, clean structure, accessible controls | `web-apple-store.md`, `components-web.md`, `templates/` |
| **`distill`** | "looks AI-made", "too noisy", "simplify", "strip slop" | Delete eyebrows, flatten nested cards, swap box grids for hairlines/bento, tighten copy | `before-after-cookbook.md`, `web-apple-store.md` |
| **`polish`** | "final pass", "make it feel better", "tighten details" | Concentric radii, optical alignment, image outlines, `tabular-nums`, browser surfaces, 44px targets | `web-apple-store.md`, `interaction-recipes.md`, `audit-and-sources.md` |
| **`animate`** | "add motion", "feels stiff", "springs", "gestures", "sheet" | Official curves, WWDC critically damped springs, velocity handoff, View Transitions, reduced motion | `motion-physics.md`, `interaction-recipes.md`, `templates/apple-motion.ts` |
| **`audit`** | "audit UI", "check contrast", "review design", "score page" | Run static linters + live rendered-DOM `apple_audit.mjs` → scored `Before / After` report | `audit-and-sources.md`, `scripts/*` |
| **`native`** | "iOS app", "SwiftUI", "macOS", "Liquid Glass", "Android parity" | Native HIG controls, `GlassEffectContainer`, SF Symbols, `.sensoryFeedback`, folding/resizable layouts | `native-apple-and-mobile.md`, `templates/AppleTheme.swift`, `AppleMacScene.swift`, `AppleMotion.kt` |

---

## Mode Playbooks

### 1. `build` (Greenfield Surface)
1. Pick surface mode (**Persuade**, **Operate**, **Read**, or **Experience**).
2. Generate or verify the project's brand accent (`python3 scripts/generate_tokens.py --accent "<hex>" --auto-fix`).
3. Lay out alternating `#ffffff` / `#f5f5f7` bands (light) and `#000000` → `#1c1c1e` → `#2c2c2e` ladder (dark).
4. Assemble semantic components with real copy and zero placeholder hype.
5. Verify with `scripts/apple_lint.py` and `node scripts/apple_audit.mjs`.

### 2. `distill` (Ruthless Anti-Slop Pass)
1. Delete every uppercase tracked eyebrow kicker above headings.
2. Collapse nested cards and repetitive 3-column icon-tile grids into hairline divider lists or asymmetric two-up bento.
3. Strip gradient blobs, glass-over-photo badges, one-sided card stripes, and invented testimonials/stats.
4. Cut copy length ~30% into sentence-case factual clauses with verb + object buttons.
5. Confirm improvement with `node scripts/apple_audit.mjs` before/after score.

### 3. `polish` (Final 10% Micro-Craft)
1. Check every nested rounded container obeys `outer = inner + padding` (`hig_checker.py concentric`).
2. Align icon+label buttons (`icon-side = text-side - 2px`), play triangles (`+2px`), and match icon strokes to text weight.
3. Add pure-neutral `1px` image outlines (`oklch(0 0 0 / 0.09)` light, `oklch(1 0 0 / 0.10)` dark), `tabular-nums`, `text-wrap: balance/pretty`, and `-webkit-font-smoothing: antialiased`.
4. Theme browser surfaces (`::selection`, `caret-color`, `:focus-visible`, `color-scheme`, `overscroll-behavior: contain`).
5. Verify 44×44px touch targets and hover gating (`@media (hover: hover) and (pointer: fine)`).

### 4. `animate` (Fluid Motion & Gestures)
1. Eliminate motion on 100+/day keyboard actions; keep routine UI under `300ms`.
2. Replace `ease-in`, `scale(0)`, and `transition: all` with `--ease-apple-out` and WWDC `bounce: 0` springs.
3. Make popovers origin-aware; wire `projectMomentum()` + `rubberband()` on draggable sheets.
4. Verify at **10% playback speed** and under `prefers-reduced-motion: reduce`.

### 5. `audit` (Evidence-First Evaluation)
1. Run static lint: `python3 scripts/apple_lint.py <src> --fail-on medium` (or `swiftui_lint.py`).
2. Run live DOM audit: `node scripts/apple_audit.mjs <url-or-html> --screenshots /tmp/audit-shots`.
3. Inspect captured desktop + mobile + dark screenshots visually.
4. Deliver a single **Verdict + Score + `| Severity | Location | Before | After | Why |`** report with no filler.

### 6. `native` (Apple Platforms & Mobile Parity)
1. Replace any web-ported navigation/bars with native `NavigationStack`, `NavigationSplitView`, `TabView`, `Form`, `ContentUnavailableView`.
2. Guard iOS 26+ Liquid Glass (`GlassEffectContainer`, `.glassEffect`) and iOS 27 folding/resizable APIs behind `#available`.
3. Run `python3 scripts/swiftui_lint.py <ios-dir>` and verify in Simulator (Light + Dark + Large Dynamic Type).

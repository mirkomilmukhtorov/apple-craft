# Audit Checklist, Automated Tools, Review Format & Reference Sources

---

## 1. Full Pre-Ship Audit Checklist

### Accessibility & Contrast
- [ ] Body and placeholder text contrast `>= 4.5:1`; large text (`>= 18pt` / `24px` or `>= 14pt` bold) and essential form boundaries `>= 3:1` (verify via `scripts/hig_checker.py`).
- [ ] Touch hit targets `>= 44×44px` (`44×44pt` iOS, `48dp` Android); dense desktop `>= 40×40px`; no overlapping hit regions.
- [ ] Semantic HTML first (`<button>` for actions, `<a>`/`<Link>` for navigation, `<label>` linked to inputs). Never `<div onClick>`.
- [ ] Icon-only buttons have `aria-label` (web) / explicit title (SwiftUI); decorative icons have `aria-hidden="true"`.
- [ ] Visible `:focus-visible` ring on every interactive element (never `outline: none` without replacement); sticky chrome never obscures focused elements.
- [ ] Async updates (toasts, inline form errors) use `aria-live="polite"`; collapsed accordions use `inert`.
- [ ] State is never conveyed by color alone (pair with icon, dot, label, or checked glyph).

### Surfaces, Geometry, Dark Mode & Typography
- [ ] Alternating surface rhythm (`#ffffff` / `#f5f5f7` light; `#000000` / `#1c1c1e` / `#2c2c2e` dark elevation ladder); zero nested cards, zero decorative glass over photos, zero uppercase eyebrow kickers.
- [ ] Nested rounded corners obey `outerRadius = innerRadius + padding` (verify via `hig_checker.py concentric`).
- [ ] Images have explicit `width`/`height` (zero CLS), `fetchpriority="high"` above fold, `loading="lazy"` below fold, and pure neutral `1px` inset outline (`oklch(0 0 0 / 0.09)` light, `oklch(1 0 0 / 0.10)` dark).
- [ ] Display headings have negative tracking (`-0.02em` to `-0.036em`, floor `-0.04em`) and `text-wrap: balance`; short paragraphs use `text-wrap: pretty`; body measure `65–75ch`; root uses `-webkit-font-smoothing: antialiased`.
- [ ] Updating prices, counters, timers, and table numbers use `tabular-nums`; flex children that truncate include `min-w-0`.
- [ ] Copy is calm, factual, sentence-case, uses true `…` (`Loading…`) and curly quotes, and uses verb + object button labels.

### Forms, Touch & Browser Chrome
- [ ] Inputs have proper `type`, `inputMode`, `name`, `autoComplete`, and `spellCheck={false}` on codes/emails; paste is never blocked.
- [ ] Errors sit inline next to fields; submit focuses first invalid field; destructive actions require confirmation or undo.
- [ ] `touch-action: manipulation` on buttons/links; `overscroll-behavior: contain` on modals/sheets/drawers; URL reflects filter/tab/pagination state where useful.
- [ ] Browser surfaces themed (`::selection`, `caret-color`, `color-scheme`, focus ring).

### Motion & Performance
- [ ] Zero `transition: all`; compositor-only properties (`transform`, `opacity`, `clip-path`, light `filter`).
- [ ] Zero `ease-in` UI entrances; zero `scale(0)` entrances (except `0.25` + `4px` blur icon crossfades); zero animations on 100+/day keyboard actions.
- [ ] Popovers/tooltips scale from their trigger (`transform-origin`); modals stay centered.
- [ ] Hover transforms gated behind `@media (hover: hover) and (pointer: fine)`.
- [ ] `prefers-reduced-motion` and `prefers-reduced-transparency` verified; motion replayed at **10% speed** in DevTools.
- [ ] `AnimatePresence` on default-visible toggles/tabs uses `initial={false}`.

---

## 2. Automated Verification Tools (`scripts/`)

Both scripts are zero-dependency Python 3 (stdlib only):

### A. Quantitative HIG Checker (`scripts/hig_checker.py`)
```bash
# Contrast ratio (default 4.5:1 normal text; add --large for 3.0:1 large text / UI boundaries)
python3 scripts/hig_checker.py contrast "#5A5A5F" "#F5F5F7"
python3 scripts/hig_checker.py contrast "#86868B" "#FFFFFF" --large

# Tap target size (default 44x44 Apple HIG; use --min 48 for Android or --min 40 for dense desktop)
python3 scripts/hig_checker.py target 44 44

# Concentric border radius check / calculator (outer = inner + padding)
python3 scripts/hig_checker.py concentric 12 8
python3 scripts/hig_checker.py concentric 12 8 --outer 12

# Batch JSON scorecard (100 base score, -10 per violation)
python3 scripts/hig_checker.py batch audit.json
```

Batch JSON format:
```json
{
  "checks": [
    { "type": "contrast", "name": "muted-on-band", "fg": "#5A5A5F", "bg": "#F5F5F7" },
    { "type": "contrast", "name": "large-muted", "fg": "#86868B", "bg": "#FFFFFF", "large": true },
    { "type": "target", "name": "close-button", "w": 44, "h": 44 },
    { "type": "concentric", "name": "feature-card", "inner": 12, "padding": 8, "outer": 20 }
  ]
}
```

### B. Static Anti-Slop CSS/TSX Linter (`scripts/apple_lint.py`)
Scans CSS, SCSS, TSX, JSX, and HTML files for mechanical craft regressions (`transition: all`, `ease-in`, `scale(0)`, un-gated hover transforms, missing `prefers-reduced-motion`, `<div onClick>`, stripped focus outlines, tinted image outlines, and uppercase eyebrow kickers):

```bash
# Lint a directory or specific files
python3 scripts/apple_lint.py src/

# JSON output for CI pipelines (fail on high or medium severity)
python3 scripts/apple_lint.py src/ --format json --fail-on medium
```

### C. Static SwiftUI HIG Linter (`scripts/swiftui_lint.py`)
Scans `.swift` files for `UIScreen.main`, deprecated `.foregroundColor()`, unlabeled icon-only `Button`s, fixed `.font(.system(size:))`, `.caption2`, implicit `.animation(...)` without `value:`, and undersized fixed frames:

```bash
python3 scripts/swiftui_lint.py ios/ --fail-on medium
```

### D. Brand Token Generator (`scripts/generate_tokens.py`)
Validates any brand hex against WCAG AA (`>= 4.5:1` with white), derives hover/focus/dark-mode readable link shades, and exports CSS, Tailwind v4 `@theme`, SwiftUI `Color`, or JSON:

```bash
python3 scripts/generate_tokens.py --accent "#047857" --format css --auto-fix
python3 scripts/generate_tokens.py --accent "#047857" --format tailwind --auto-fix
python3 scripts/generate_tokens.py --accent "#047857" --format swift --auto-fix
```

### E. Live Rendered-DOM Chrome Auditor (`scripts/apple_audit.mjs`)
Launches local Chrome/Chromium via raw Chrome DevTools Protocol (zero npm packages) to measure real rendered contrast (including sliding sibling tab indicators), `44×44px` mobile hit targets, concentric nested radii, horizontal overflow, broken/unsized images, stuck `opacity: 0` reveals, and `prefers-reduced-motion` compliance — outputting a 0–100 Apple Craft Score and optional Light/Dark screenshots:

```bash
node scripts/apple_audit.mjs http://localhost:3000 --fail-under 90 --screenshots /tmp/audit
node scripts/apple_audit.mjs demo/index.html --format json
```

### F. Post-Edit Guard Hook (`scripts/post_edit_hook.py`)
Wired automatically when installing with `--with-hook`: runs `apple_lint.py` / `swiftui_lint.py` on every edited UI file in under 40 ms so mechanical regressions surface immediately while coding.

---

## 3. UI Code Review Output Format

When reviewing an interface with this skill, lead with the **Verdict** (`Approve`, `Needs changes`, or `Block`) and report findings in one markdown table—never split `Before:` / `After:` lines:

| Severity | Location | Before | After | Why |
| --- | --- | --- | --- | --- |
| `HIGH` | `Header.tsx:42` | `onClick` on `<div>` | `<button type="button">` with `min-h-11` | Keyboard inaccessible and fails 44px target |
| `MEDIUM` | `Dropdown.css:18` | `transition: all 300ms ease-in` | `transition: transform 180ms var(--ease-apple-out), opacity 180ms var(--ease-apple-out)` | Avoid `all` and sluggish `ease-in`; keep UI `< 300ms` |
| `LOW` | `Card.tsx:12` | `rounded-xl p-2` wrapping `rounded-xl` | `rounded-2xl p-2` wrapping `rounded-lg` | Concentric border radius (`16 = 8 + 8`) |

Tag verification status clearly: verified by tool/browser/simulator vs. not yet verified on device.

---

## 4. Brand Pairing Guide (Keep Identity Distinct)

`apple-craft` supplies the **structural grammar**—not a one-size-fits-all color scheme. To keep every product unmistakably its own brand:

1. **Keep the Apple neutral foundation:** `#ffffff` / `#f5f5f7` alternating bands, `#f2f2f5` controls, `#e8e8ec` hairlines, dark elevation ladder (`#000000` → `#1c1c1e` → `#2c2c2e`), layered `oklch` shadows, pure-neutral image outlines, official curves, and critically damped springs.
2. **Swap exactly three brand variables:**
   - `--brand-action`: one primary commit color verified `>= 4.5:1` with white text (e.g., `#0071e3` cobalt, `#047857` emerald, `#b45309` amber, or `#1d1d1f` obsidian).
   - `--apple-ink`: neutral `#1d1d1f` or a deep tinted ink that harmonizes with the brand accent.
   - Display/body typography: system San Francisco stack for native-feeling utilities, or a self-hosted display/body pairing for editorial products.
3. **Never tint photo edges or neutral cards heavily**—let real photography and the single action color carry identity.

---

## 5. Curated Reference Library & Inspiration Sources

### Official Apple Design & WWDC
- Apple Human Interface Guidelines: https://developer.apple.com/design/human-interface-guidelines
- Apple HIG — Motion: https://developer.apple.com/design/human-interface-guidelines/motion
- Apple HIG — Materials: https://developer.apple.com/design/human-interface-guidelines/materials
- Apple HIG — Typography: https://developer.apple.com/design/human-interface-guidelines/typography
- Apple HIG — Accessibility: https://developer.apple.com/design/human-interface-guidelines/accessibility
- Apple Fonts (SF Pro, SF Compact, SF Mono, New York): https://developer.apple.com/fonts/
- WWDC25 Session 219 — *Meet Liquid Glass*: https://developer.apple.com/videos/play/wwdc2025/219/
- WWDC18 — *Designing Fluid Interfaces* (interruptibility, velocity handoff, momentum projection, rubber-banding)
- WWDC20 — *The Details of UI Typography* (optical sizing, size-specific tracking & leading)
- WWDC26 — *Principles of Great Design* (Purpose, Agency, Responsibility, Familiarity, Flexibility, Simplicity, Craft, Delight)

### Web Motion, Easing & Component Craft
- Easing curve pickers: https://easing.dev/ and https://easings.co/
- Micro-interaction & stepper/loading inspiration: https://designbookmark.com/motion
- Motion Primitives (sliding `layoutId` tabs, disclosures): https://motion-primitives.com/
- Product UI motion pacing: https://prompt-motion.com/?tag=product-ui
- Component patterns (Number Flow, Selector Chips, Steppers): https://21st.dev/ and https://animate-ui.com/
- WCAG 2.2 Contrast Minimum: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html

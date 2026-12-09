# Apple Store Web Visual System

Brand-agnostic web visual architecture built around Apple Store surface rhythm, layered `oklch` elevation, optical typography, and accessible browser chrome. Pair these neutral tokens with **one project-specific primary action color** and ink color.

---

## 1. Core Neutral & Elevation Tokens (CSS)

```css
:root {
  /* Apple Store neutral grounds & structure */
  --apple-white: #ffffff;
  --apple-band: #f5f5f7;
  --apple-control: #f2f2f5;
  --apple-hair: #e8e8ec;
  --apple-tile: #ececf0;
  --apple-ink: #1d1d1f;         /* override with project ink if desired */
  --apple-muted: #5a5a5f;       /* >= 4.5:1 on #ffffff and #f5f5f7 */

  /* Replace per project: ONE primary action color (>= 4.5:1 with white text) */
  --brand-action: #0071e3;
  --brand-action-hover: #0066cc;
  --brand-focus-ring: rgb(0 113 227 / 0.16);

  /* Radii hierarchy (concentric: outer = inner + padding) */
  --radius-control: 8px;        /* buttons, compact inputs */
  --radius-card: 12px;          /* inputs, small cards, image plates */
  --radius-panel: 16px;         /* modals, sheets, grouped panels */
  --radius-feature: 24px;       /* hero frames, bento cards, editorial frames */
  --radius-pill: 999px;

  /* Official apple.com motion curves */
  --ease-apple-out: cubic-bezier(0.33, 1, 0.68, 1);
  --ease-apple-decel: cubic-bezier(0, 0, 0.5, 1);
  --ease-apple-curtain: cubic-bezier(0.4, 0, 0.6, 1);
  --ease-apple-drawer: cubic-bezier(0.32, 0.72, 0, 1);

  /* Layered transparent shadows (Light Mode) */
  --shadow-apple-card:
    0 0 0 1px oklch(0 0 0 / 0.06),
    0 1px 2px -1px oklch(0 0 0 / 0.05),
    0 2px 6px 0 oklch(0 0 0 / 0.03);
  --shadow-apple-card-hover:
    0 0 0 1px oklch(0 0 0 / 0.10),
    0 2px 4px -1px oklch(0 0 0 / 0.06),
    0 6px 16px -4px oklch(0 0 0 / 0.06);
  --shadow-apple-float:
    0 0 0 1px oklch(0 0 0 / 0.07),
    0 12px 32px -8px oklch(0 0 0 / 0.16),
    0 2px 6px -1px oklch(0 0 0 / 0.06);

  /* Image micro-outline: pure neutral black (never tinted slate/zinc) */
  --outline-image: oklch(0 0 0 / 0.09);
}

/* Dark Mode: simplify resting shadows to a crisp white translucent ring */
:root[data-theme="dark"],
.dark {
  color-scheme: dark;
  --apple-white: #141416;
  --apple-band: #0b0b0d;
  --apple-control: #1c1c1f;
  --apple-hair: oklch(1 0 0 / 0.10);
  --apple-tile: #1f1f23;
  --apple-ink: #f5f5f7;
  --apple-muted: #a1a1a6;

  --shadow-apple-card: 0 0 0 1px oklch(1 0 0 / 0.08);
  --shadow-apple-card-hover: 0 0 0 1px oklch(1 0 0 / 0.14);
  --shadow-apple-float:
    0 0 0 1px oklch(1 0 0 / 0.12),
    0 18px 48px -12px oklch(0 0 0 / 0.55);
  --outline-image: oklch(1 0 0 / 0.10);
}
```

---

## 2. Full-Bleed Alternating Surface Rhythm

Alternate clean white (`#ffffff`) and neutral (`#f5f5f7`) horizontal bands so sections separate naturally without boxing every block into cards. This technique creates full-bleed bands inside a centered `max-w-7xl` container with zero horizontal scrollbar overflow:

```css
.storefront-curtain {
  overflow-x: clip;
}

.apple-band {
  position: relative;
  --band-bg: transparent;
  background-color: var(--band-bg);
  box-shadow: 0 0 0 100vmax var(--band-bg);
  clip-path: inset(0 -100vmax);
}

.apple-band--white { --band-bg: var(--apple-white); }
.apple-band--neutral { --band-bg: var(--apple-band); }

.storefront-screen {
  padding-block: clamp(3rem, 6.5vw, 5.5rem);
}
```

---

## 3. Shadows vs. Borders & Concentric Radii

### When to use shadows vs. borders
- **Use layered `oklch` shadows** (`--shadow-apple-card` / `--shadow-apple-float`): cards, elevated containers, buttons with outlined elevation, dropdowns, popovers, dialogs, sticky bars. Shadows adapt over any background; solid borders look muddy.
- **Use `1px` borders** (`var(--apple-hair)`): list dividers, table rows, layout separators, active focus/selection borders, and essential form input boundaries (must hit `>= 3:1` contrast).
- **Never double-declare elevation:** Don't put a heavy `1px` solid border *and* a wide soft shadow on a resting card (ghost card).

### Concentric Border Radius
Whenever one rounded box sits closely inside another (`padding <= 24px`):

```text
outerRadius = innerRadius + padding
```

- Example: outer card `20px`, `8px` padding → inner media/panel `12px`.
- Tailwind: outer `rounded-2xl p-2` (`16px` + `8px`) → inner `rounded-lg` (`8px`).
- If padding exceeds `24px`, treat the surfaces as independent layers.

### Image Micro-Outlines
Bright photos bleed into `#ffffff` or `#f5f5f7` grounds. Frame editorial photography with an inset `1px` pure-neutral outline (never slate/zinc/brand tint, which reads as dirt on the edge):

```css
.editorial-frame {
  position: relative;
  overflow: clip;
  border-radius: var(--radius-feature);
  background: var(--apple-band);
  outline: 1px solid var(--outline-image); /* oklch(0 0 0 / 0.09) light, oklch(1 0 0 / 0.10) dark */
  outline-offset: -1px;
}
```

---

## 4. Translucent Materials, Vibrancy & Fallbacks

Apply translucent frosted glass (`backdrop-filter`) **only to floating functional chrome** (sticky headers, bottom bars, floating pill controls, curtains)—never as decorative glass badges over photos and never stacked glass-on-glass.

```css
.apple-frosted-bar {
  background: rgb(255 255 255 / 0.72);
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border-bottom: 1px solid oklch(0 0 0 / 0.06);
}

/* Mandatory accessibility fallbacks */
@media (prefers-reduced-transparency: reduce) {
  .apple-frosted-bar,
  .search-panel {
    background-color: var(--apple-white) !important;
    backdrop-filter: none !important;
    -webkit-backdrop-filter: none !important;
  }
}

@media (prefers-contrast: more) {
  .apple-frosted-bar {
    background-color: var(--apple-white);
    border-bottom: 1px solid var(--apple-ink);
  }
}
```

- **Scroll edge effects:** Prefer a subtle blur/gradient fade or hairline that appears only when scrolled past `0`, rather than a heavy permanent divider.
- **Vibrancy over blur:** Never place flat light-gray text on translucent surfaces; increase text contrast and slightly bump weight (`500`) so labels remain `>= 4.5:1` over scrolling photography.

---

## 5. Typography & Optical Craft

From WWDC 2020 *The Details of UI Typography* and web rendering best practices:

```css
html {
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  -webkit-text-size-adjust: 100%;
  text-rendering: optimizeLegibility;
  font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

.display-headline {
  font-size: clamp(2.25rem, 1.35rem + 3vw, 3.65rem);
  font-weight: 600;
  line-height: 1.06;
  letter-spacing: -0.032em; /* size-specific: -0.02em to -0.036em; never tighter than -0.04em */
  font-optical-sizing: auto;
  text-wrap: balance;
}

p, li, figcaption {
  line-height: 1.55;
  letter-spacing: 0;        /* never inherit negative display tracking into body copy */
  text-wrap: pretty;        /* prevents dangling orphans on short-to-medium paragraphs */
}

.numeric {
  font-variant-numeric: tabular-nums; /* prices, counters, timers, table columns */
}
```

- **Tracking scales inversely with size:** Large display headings tighten (`-0.02em` to `-0.036em`); body stays near `0`; tiny metadata (`12–13px`) gets `0` to `+0.01em`.
- **Leading scales inversely with size:** Display `1.0–1.12`, section titles `1.2–1.3`, body `1.5–1.65`.
- **Measure:** Keep reading copy within `65–75ch`.
- **Sentence case:** No uppercase eyebrows/kickers above headings; let size + weight carry hierarchy.
- **Typographic punctuation:** Use true ellipsis `…` (not `...`), curly quotes `“ ”`, and non-breaking spaces (`10&nbsp;MB`, `⌘&nbsp;K`).
- **Multilingual & extended scripts:** Verify glyph stroke parity across scripts (extended Cyrillic, Greek, Arabic, CJK); scope an explicit fallback family via `[lang="..."]` when a Latin display font lacks extended glyphs so fallback characters never render visibly heavier.

---

## 6. Icons, Optical Alignment & Hit Areas

### Icon stroke matched to text weight (24px grid)
| Adjacent text weight | Stroke width |
| --- | --- |
| Regular (`400`, 14–16px) | `1.5px` |
| Medium / Semibold (`500–600`) | `2px` |
| Bold (`700`) or standalone emphasis | `2.5px` |

- **One `currentColor` SVG per icon:** Drive hover, selected, and disabled states through CSS color/opacity—never separate colored SVG assets.
- **Outline default, fill active:** Outline for resting navigation/rows; filled glyph for selected tabs, bookmarks, likes.
- **RTL mirroring:** Flip directional icons (`scale: -1 1` under `[dir="rtl"]`: chevrons, arrows, indent); never flip brand marks, checkmarks, clocks, or media controls.
- **Optical alignment:**
  - Icon + label buttons: give the icon side `2px` less horizontal padding (`padding: 0 14px 0 16px` for trailing icon).
  - Play triangles: nudge `+2px` right so visual weight centers.
- **Minimum hit areas (`44×44px` touch / `>= 40×40px` dense desktop):** When a visible icon/checkbox is smaller (e.g., `20×20px`), expand its hit area with a centered `::after` pseudo-element (`44×44px`) without overlapping sibling controls.

---

## 7. Browser Surfaces & Touch Discipline

Style the defaults browsers ship unstyled—this is one of the strongest signals of real craft:

```css
::selection {
  background: color-mix(in oklch, var(--brand-action) 18%, transparent);
  color: var(--apple-ink);
}

input, textarea {
  caret-color: var(--brand-action);
}

:focus-visible {
  outline: 2px solid var(--brand-action);
  outline-offset: 2px;
}

button, a, [role="button"] {
  touch-action: manipulation; /* removes double-tap zoom delay */
  -webkit-tap-highlight-color: transparent;
}

.modal, .sheet, .drawer {
  overscroll-behavior: contain; /* prevents scroll chaining to background page */
}

/* Gate hover effects so touch taps never stick in hover state */
@media (hover: hover) and (pointer: fine) {
  .interactive-card:hover {
    box-shadow: var(--shadow-apple-card-hover);
  }
}
```

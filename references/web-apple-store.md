# Apple Store Web Visual System

Brand-agnostic web visual architecture built around Apple Store surface rhythm, layered `oklch` elevation, true dark-mode surfaces, optical typography, Apple micro-copy discipline, and accessible browser chrome. Pair these neutral tokens with **one project-specific primary action color** and ink color.

---

## 1. Core Neutral & Elevation Tokens (CSS)

For a ready-to-drop stylesheet with all tokens, bands, dark mode, frosted chrome, and browser surfaces, copy [../templates/apple-tokens.css](../templates/apple-tokens.css).

```css
:root {
  /* Apple Store light neutral grounds & structure */
  --apple-white: #ffffff;
  --apple-band: #f5f5f7;
  --apple-control: #f2f2f5;
  --apple-hair: #e8e8ec;
  --apple-tile: #ececf0;
  --apple-ink: #1d1d1f;
  --apple-muted: #5a5a5f;       /* 6.3:1 on #f5f5f7, 6.8:1 on #ffffff */

  /* Replace per project: ONE primary action color (>= 4.5:1 with white text) */
  --brand-action: #0071e3;      /* 4.7:1 with #ffffff */
  --brand-action-hover: #0066cc;
  --brand-focus-ring: rgb(0 113 227 / 0.16);

  /* Radii hierarchy (concentric: outer = inner + padding) */
  --radius-control: 8px;
  --radius-card: 12px;
  --radius-panel: 16px;
  --radius-feature: 24px;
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

  --outline-image: oklch(0 0 0 / 0.09);
}
```

---

## 2. True Apple Dark Mode (Elevation Ladder & Media Discipline)

Apple never inverts light mode into flat `#000000` boxes with neon borders. Instead, dark mode communicates depth through a **calm elevated gray ladder**:

| Layer | Light Mode | Apple Dark Mode | Role |
| --- | --- | --- | --- |
| Base ground (recessed) | `#f5f5f7` | `#000000` (or `#0b0b0d`) | Page canvas, alternating dark band |
| Primary surface | `#ffffff` | `#1c1c1e` | Cards, inset panels, modals |
| Secondary / elevated surface | `#f2f2f5` | `#2c2c2e` | Inputs, search pills, popovers, sheets |
| Tertiary / hover fill | `#ececf0` | `#3a3a3c` | Pressed controls, hovered pills |
| Hairline separator | `#e8e8ec` | `oklch(1 0 0 / 0.12)` | Row dividers, structural boundaries |
| Primary / secondary ink | `#1d1d1f` / `#5a5a5f` | `#f5f5f7` / `#a1a1a6` | High contrast without harsh halation |
| Resting card edge | Layered `oklch` shadow | `0 0 0 1px oklch(1 0 0 / 0.08)` | Single crisp translucent white ring |
| Image edge | `oklch(0 0 0 / 0.09)` | `oklch(1 0 0 / 0.10)` | Pure white only (never tinted gray) |

Dark-mode craft rules:
1. **Set `color-scheme: dark`** on `:root[data-theme="dark"]` / `.dark` so native scrollbars, form controls, and date pickers adopt dark chrome automatically.
2. **Desaturate bright accents slightly on dark grounds** (`#2997ff` for inline text links on dark instead of `#0071e3`, while keeping filled button surfaces `>= 4.5:1` with their label).
3. **Protect white-background product photos:** Keep product photography stages a soft neutral (`#f2f2f5` or `#e8e8ec` with gentle corner radius) instead of dumping bright white cutouts onto pure `#000000`, or use dark-lit product photography where available.

---

## 3. Full-Bleed Alternating Surface Rhythm

Alternate clean white (`#ffffff`) and neutral (`#f5f5f7`) horizontal bands so sections separate naturally without boxing every block into cards. This creates full-bleed bands inside a centered `max-w-7xl` container with zero horizontal scrollbar overflow:

```css
.storefront-curtain { overflow-x: clip; }

.apple-band {
  position: relative;
  --band-bg: transparent;
  background-color: var(--band-bg);
  box-shadow: 0 0 0 100vmax var(--band-bg);
  clip-path: inset(0 -100vmax);
}

.apple-band--white { --band-bg: var(--apple-white); }
.apple-band--neutral { --band-bg: var(--apple-band); }

.storefront-screen { padding-block: clamp(3rem, 6.5vw, 5.5rem); }
```

---

## 4. Shadows vs. Borders, Concentric Radii & Image Outlines

- **Shadows vs. borders:**
  - Use **layered transparent `oklch` shadows** (`--shadow-apple-card`, `--shadow-apple-float`) for cards, elevated panels, dropdowns, modals, and floating bars.
  - Use **`1px` borders** (`var(--apple-hair)`) for dividers, table rows, layout separators, active focus/selection borders, and essential form input boundaries (`>= 3:1` contrast).
  - Never combine a solid `1px` border and a wide soft shadow on a resting card (ghost card).
- **Concentric border radius:** For nested rounded containers with `padding <= 24px`, enforce:
  ```text
  outerRadius = innerRadius + padding
  ```
  Verify with `python3 scripts/hig_checker.py concentric <inner> <padding>`.
- **Image micro-outlines:** Frame bright editorial photography with an inset `1px` pure-neutral outline (`outline: 1px solid var(--outline-image); outline-offset: -1px;`)—never slate/zinc/brand tint, which picks up surface color and reads as dirt on the edge.

---

## 5. Translucent Materials, Vibrancy & Fallbacks

Apply `backdrop-filter` **only to floating functional chrome** (sticky headers, bottom bars, floating pill controls, curtains)—never as decorative glass badges over photos and never stacked glass-on-glass.

```css
.apple-frosted-bar {
  background: rgb(255 255 255 / 0.72);
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border-bottom: 1px solid oklch(0 0 0 / 0.06);
}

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

- **Scroll edge separation:** Keep the sticky bar hairline invisible at scroll `y = 0` and reveal it cleanly once content scrolls underneath.
- **Vibrancy over blur:** Never place flat light-gray text on translucent layers; bump contrast and weight (`500`) so labels remain `>= 4.5:1` over moving photography.

---

## 6. Typography & Optical Craft

From WWDC 2020 *The Details of UI Typography*:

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
  letter-spacing: -0.032em; /* size-specific: -0.02em to -0.036em; floor -0.04em */
  font-optical-sizing: auto;
  text-wrap: balance;
}

p, li, figcaption {
  line-height: 1.55;
  letter-spacing: 0;
  text-wrap: pretty;
}

.numeric { font-variant-numeric: tabular-nums; }
```

- **Tracking & leading scale inversely with size:** Display `1.0–1.12` / `-0.02em` to `-0.036em`; section titles `1.2–1.3` / `-0.014em`; body `1.5–1.65` / `0`.
- **Measure:** Keep reading columns within `65–75ch`.
- **Punctuation:** Use true ellipsis `…` (`Loading…`), curly quotes `“ ”`, and non-breaking spaces (`10&nbsp;MB`, `⌘&nbsp;K`).
- **Multilingual & extended scripts:** Verify glyph stroke parity across scripts (extended Cyrillic, Greek, Arabic, CJK); scope an explicit fallback family via `[lang="..."]` when a Latin display face lacks extended glyphs so fallback characters never bold unevenly.

---

## 7. Apple Micro-Copy & Writing Voice

Half of what makes an interface feel like Apple is calm, disciplined writing:
- **Short rhythmic clauses over paragraphs:** Lead with what changed or what the product does, then one crisp supporting clause.
- **Concrete facts over hollow adjectives:** Prefer `"18-hour battery"`, `"Under 250 ms sync"`, or `"Encrypted end to end"` over `"Blazingly fast, revolutionary, next-generation solution"`.
- **Sentence case everywhere:** No `ALL CAPS` kickers, no title-cased sentences, no exclamation marks on routine UI confirmations.
- **Verb + Object buttons:** `"Save changes"`, `"Export CSV"`, `"Delete workspace"`—never vague `"Submit"`, `"Click here"`, or `"OK"` on destructive actions.
- **Calm, recovery-first errors:** State what happened plainly + the exact fix (`"Couldn't save changes. Check your connection and try again."`), never blame the user or dump raw error codes.
- **Useful empty states:** Name what lives here and give one direct action to create or reset filters—never write cutesy jokes or guilt copy.

---

## 8. Icons, Optical Alignment & Browser Surfaces

### Icon stroke matched to text weight (24px grid)
| Adjacent text weight | Stroke width |
| --- | --- |
| Regular (`400`, 14–16px) | `1.5px` |
| Medium / Semibold (`500–600`) | `2px` |
| Bold (`700`) or standalone emphasis | `2.5px` |

- **One `currentColor` SVG per icon**; outline default, filled active; flip directional icons in RTL (`scale: -1 1`) without flipping logos, checkmarks, or media controls.
- **Optical alignment:** Icon-side button padding = `text-side - 2px`; shift play triangles `+2px` right.
- **Hit areas:** Minimum `44×44px` touch (`>= 40×40px` dense desktop); expand small icons via a non-overlapping `::after` pseudo-element.
- **Browser surfaces:** Always theme `::selection`, `caret-color`, `:focus-visible`, `touch-action: manipulation`, `-webkit-tap-highlight-color: transparent`, and `overscroll-behavior: contain` on overlays, and gate hover elevation behind `@media (hover: hover) and (pointer: fine)`.

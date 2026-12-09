# Apple Store Web Visual System

Brand-agnostic web visual architecture grounded in verified live `apple.com` typography scales, layout breakpoints, radii, frosted blur tiers, layered `oklch` elevation, true dark-mode surfaces, and Apple micro-copy discipline. Pair these neutral tokens with **one project-specific primary action color** and ink color.

---

## 1. Core Neutral, Link & Elevation Tokens (CSS)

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
  --apple-muted: #5a5a5f;        /* >= 6.3:1 on #f5f5f7 and #ffffff */

  /* Replace per project: ONE primary action color + accessible text-link variant */
  --brand-action: #0071e3;       /* filled buttons & focus rings (4.7:1 with white) */
  --brand-action-hover: #0066cc;
  --brand-link: #0066cc;         /* inline links on #ffffff (5.57:1) & #f5f5f7 (5.11:1) */
  --brand-focus-ring: rgb(0 113 227 / 0.16);

  /* Verified apple.com 6-step radius hierarchy */
  --radius-control: 8px;         /* compact buttons & tight controls */
  --radius-card: 12px;           /* inputs, configurator option tiles */
  --radius-panel: 16px;          /* settings panels, sheets */
  --radius-store-card: 18px;     /* standard Store cards & mobile sheet top radius */
  --radius-product-card: 20px;   /* medium hardware cards */
  --radius-showcase: 28px;       /* flagship showcase cards & large modals */
  --radius-pill: 999px;          /* CTAs, search pill, tabnav, floating gallery pill */

  /* Verified apple.com frosted blur tiers */
  --blur-bar: saturate(180%) blur(20px); /* sticky localnav & frosted bars */
  --blur-pill: blur(20px);               /* floating gallery pills & tabnav platters */
  --blur-modal: blur(32px);              /* full-screen / sheet modal backdrops */

  /* Verified apple.com motion curves */
  --ease-apple-curtain: cubic-bezier(0.4, 0, 0.6, 1);    /* #1 live apple.com curve */
  --ease-apple-decel: cubic-bezier(0, 0, 0.5, 1);        /* primary deceleration */
  --ease-apple-classic: cubic-bezier(0.28, 0.11, 0.32, 1); /* smooth nav & scroll ease */
  --ease-apple-swift: cubic-bezier(0, 0, 0.2, 1);        /* swift UI settle */
  --ease-apple-out: cubic-bezier(0.33, 1, 0.68, 1);      /* .tabnav & crisp reveals */
  --ease-apple-drawer: cubic-bezier(0.32, 0.72, 0, 1);   /* iOS drawer / sheet slide */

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

> **Why Apple separates `--brand-action` (`#0071e3`) from `--brand-link` (`#0066cc`):** `#0071e3` passes `4.7:1` with white button text, but drops to `4.2:1` when used as inline text on `#f2f2f5` controls. Stepping inline links one notch darker (`#0066cc`, `5.11:1` on `#f5f5f7`) keeps every light band WCAG AA compliant.

---

## 2. Verified `apple.com` Typography Scale (San Francisco Optical Curve)

Measured directly from live `apple.com` stylesheets. Notice how San Francisco switches optical masters at `20px`: **Display** (`>= 21px`) starts slightly positive (`+0.011em`) and tightens smoothly through `0` at `40px` to `-0.015em` at `80–96px`; **Text** (`<= 17px`) uses tight negative tracking (`-0.022em` at `17px` body) for dense legibility:

| Role | Size | Line-Height | Weight | Letter-Spacing | Use |
| --- | --- | --- | --- | --- | --- |
| Standalone Display | `96px` | `1.04` | `600` | `-0.015em` | Flagship hero statement (desktop XL) |
| Super Display | `80px` | `1.05` | `600` | `-0.015em` | Primary hero headline |
| Elevated Headline | `64px` | `1.06` | `600` | `-0.009em` | Major section headline |
| Headline | `48px` | `1.08` | `600` | `-0.003em` | Standard section title |
| Reduced Headline | `40px` | `1.10` | `600` | `0em` | Secondary section / tablet hero |
| Callout | `32px` | `1.125` | `600` | `+0.004em` | Feature bento lead / mobile hero |
| Tile Headline | `28px` | `1.14` | `600` | `+0.007em` | Store card & shelf headline |
| Intro Elevated | `24px` | `1.33` | `400` | `+0.009em` | Hero lede (`1.17` when `600`) |
| Intro | `21px` | `1.38` | `400` | `+0.011em` | Section subhead |
| **Body (Apple standard)** | **`17px`** | **`1.47`** | **`400`** | **`-0.022em`** | Default prose (`1.24` tight in tiles) |
| Body Reduced | `14px` | `1.43` | `400` | `-0.016em` | Prices, secondary UI, controls |
| Caption / Footer | `12px` | `1.33` | `400` | `-0.010em` | Footnotes, legal bar, directory links |

- Apply `-webkit-font-smoothing: antialiased` on `html`, `text-wrap: balance` on display/headlines, `text-wrap: pretty` on short copy, `65–75ch` reading measure, and `font-variant-numeric: tabular-nums` on dynamic numbers.
- When pairing a non-SF custom display font (which often needs tighter optical tracking), keep display tracking between `-0.02em` and `-0.036em` (never tighter than `-0.04em`) and reset body tracking to `0`.

---

## 3. Verified `apple.com` Breakpoints & Container Grid

| Breakpoint | Media Query | Container Max-Width | Grid Notes |
| --- | --- | --- | --- |
| **XLarge** | `min-width: 1441px` | `1680px` hero · `1260px` bento | `24px` column & row inner gutters |
| **Large (Desktop)** | `1069px – 1440px` | `980px` editorial/footer · `1260px` shelf | `44px` global nav + `52px` sticky localnav |
| **Medium (Tablet)** | `735px – 1068px` | `692px` editorial | `<= 1023px` store grid collapse; `<= 833px` nav & footer accordion |
| **Small (Mobile)** | `max-width: 734px` | `87.5%` fluid (`420px` hero text cap) | `<= 480px` compact phone spacing |

---

## 4. True Apple Dark Mode (Elevation Ladder & Media Discipline)

| Layer | Light Mode | Apple Dark Mode | Role |
| --- | --- | --- | --- |
| Base ground (recessed) | `#f5f5f7` | `#000000` | Page canvas, dark ground |
| Primary surface | `#ffffff` | `#1c1c1e` | Cards, inset panels, modals |
| Secondary / elevated surface | `#f2f2f5` | `#2c2c2e` | Inputs, search pills, popovers, sheets |
| Tertiary / hover fill | `#ececf0` | `#3a3a3c` | Pressed controls, hovered pills |
| Hairline separator | `#e8e8ec` | `oklch(1 0 0 / 0.12)` | Row dividers, structural boundaries |
| Primary / secondary ink | `#1d1d1f` / `#5a5a5f` | `#f5f5f7` / `#a1a1a6` | Crisp contrast without glare |
| Inline link color | `#0066cc` | `#2997ff` | Accessible text links on both grounds |
| Resting card edge | Layered `oklch` shadow | `0 0 0 1px oklch(1 0 0 / 0.10)` | Single crisp translucent white ring |
| Image edge | `oklch(0 0 0 / 0.09)` | `oklch(1 0 0 / 0.10)` | Pure neutral only (never tinted gray) |

Always set `color-scheme: dark` on `:root[data-theme="dark"]` / `.dark`, and keep white-background product cutouts inside neutral stages so they never glare on `#000000`.

---

## 5. Full-Bleed Alternating Surface Rhythm, Shadows & Radii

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

- **Shadows vs. borders:** Layered transparent `oklch` shadows for cards/containers/floating bars; `1px` borders for dividers, table rows, focus/selection edges, and essential input boundaries (`>= 3:1`). Never double-declare both (ghost card).
- **Concentric border radius:** For nested rounded containers with `padding <= 24px`, enforce `outerRadius = innerRadius + padding` (`python3 scripts/hig_checker.py concentric <inner> <padding>`).
- **Image micro-outlines:** `outline: 1px solid var(--outline-image); outline-offset: -1px;` (`oklch(0 0 0 / 0.09)` light, `oklch(1 0 0 / 0.10)` dark).

---

## 6. Translucent Materials, Vibrancy & Fallbacks

Apply `backdrop-filter` **only to floating functional chrome** (sticky bars, floating gallery pills, tabnav platters, modal backdrops)—never glass badges over photos and never glass-on-glass:

```css
.apple-frosted-bar {
  background: rgb(255 255 255 / 0.72);
  backdrop-filter: var(--blur-bar);
  -webkit-backdrop-filter: var(--blur-bar);
  border-bottom: 1px solid oklch(0 0 0 / 0.06);
}

@media (prefers-reduced-transparency: reduce) {
  .apple-frosted-bar, .search-panel {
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

---

## 7. Apple Micro-Copy, Icons & Browser Surfaces

- **Micro-copy voice:** Short rhythmic clauses, concrete numbers over adjectives (`"240 ms p95"` not `"blazingly fast"`), sentence case throughout, verb + object buttons (`"Save changes"`, `"Create workspace"`), calm recovery-first errors, useful empty states, true `…` and curly quotes.
- **Icons:** Match stroke to adjacent text (`1.5px` regular, `2px` medium/semibold, `2.5px` bold); one `currentColor` SVG per icon; outline default / filled active; optical padding (`icon-side = text-side - 2px`, play triangle `+2px`); RTL mirror directional arrows only.
- **Hit areas & browser surfaces:** `>= 44×44px` touch (`>= 40px` dense desktop), expanded with `::before`/`::after` when visible glyph is smaller; theme `::selection`, `caret-color`, `:focus-visible`, `touch-action: manipulation`, `-webkit-tap-highlight-color: transparent`, `overscroll-behavior: contain`, and gate hover transforms behind `@media (hover: hover) and (pointer: fine)`.

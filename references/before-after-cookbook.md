# Before → After Anti-Slop Cookbook

Concrete side-by-side transformations showing how to replace generic AI-template UI with calm, intentional Apple craft.

---

## 1. Marketing Hero (Stop Stacking Eyebrow + Gradient + Blob)

| Before (Generic Template) | After (Apple Craft) | Why |
| --- | --- | --- |
| `<span className="text-xs uppercase tracking-widest text-indigo-500">INTRODUCING 2.0</span>` above gradient `<h1>` on dark purple radial glow | Delete eyebrow; clean `#ffffff` band, `clamp(2.25rem, 1.35rem + 3vw, 3.65rem)` `font-semibold tracking-[-0.032em] text-balance` in `#1d1d1f`, one primary pill CTA, crisp `editorial-frame` visual | Eyebrow kickers and gradient blobs add noise; typography, spacing, and real imagery carry authority |

---

## 2. Feature Section (Stop Using 6 Identical Icon-Tile Cards)

```tsx
// Before — repetitive 6-card icon-tile grid (boxed chrome, weak hierarchy)
<div className="grid grid-cols-3 gap-6">
  {features.map((f) => (
    <div key={f.id} className="rounded-xl border border-gray-200 bg-white p-6 shadow-md">
      <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-lg bg-blue-50 text-blue-600">
        <f.icon />
      </div>
      <h3 className="font-bold">{f.title}</h3>
      <p className="text-sm text-gray-500">{f.desc}</p>
    </div>
  ))}
</div>

// After — architectural two-up bento on alternating #f5f5f7 band, or clean hairline divider list
<section className="apple-band apple-band--neutral storefront-screen">
  <div className="mx-auto grid max-w-6xl gap-5 md:grid-cols-2">
    <article className="apple-bento-card flex flex-col justify-between p-8">
      <div>
        <h3 className="text-2xl font-semibold tracking-[-0.024em] text-balance">Instant sync across devices</h3>
        <p className="mt-2 max-w-md text-[var(--apple-muted)] text-pretty">
          Changes appear on your Mac and iPhone in under 250 ms with zero manual refresh.
        </p>
      </div>
      <img src="/sync-preview.webp" width={960} height={540} alt="Multi-device sync view"
           className="mt-6 rounded-2xl outline outline-1 -outline-offset-1 outline-black/10 dark:outline-white/10" />
    </article>
  </div>
</section>
```

---

## 3. Card Elevation & Concentric Corners

```css
/* Before — ghost card (border + wide shadow) + mismatched nested radius */
.card {
  border: 1px solid #d1d5db;
  border-radius: 12px;
  padding: 8px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.12);
}
.card-media { border-radius: 12px; } /* pinched corners! */

/* After — single layered transparent oklch shadow + concentric corners (20 = 12 + 8) */
.card {
  background: var(--apple-white);
  border-radius: 20px;
  padding: 8px;
  box-shadow: var(--shadow-apple-card);
  transition: box-shadow 180ms var(--ease-apple-out);
}
.card-media {
  border-radius: 12px;
  outline: 1px solid var(--outline-image);
  outline-offset: -1px;
}
```

---

## 4. Settings / Account Screen (Stop Nesting Cards Inside Cards)

| Before | After | Why |
| --- | --- | --- |
| Bordered card per setting inside a bordered panel with heavy shadows and `Save` buttons on every row | One `.apple-inset-group` (`#ffffff` on `#f5f5f7` band) with `1px solid var(--apple-hair)` row dividers, `min-h-14` tappable rows, inline switches, and one calm commit action where needed | Mirrors iOS Settings / Apple Account: zero box-in-box clutter and fast scanning |

---

## 5. Popover / Dropdown Entrance (Origin, Easing & Scale)

```css
/* Before — center origin, sluggish ease-in, scale(0), transition: all */
.dropdown {
  transform-origin: center;
  transform: scale(0);
  transition: all 350ms ease-in;
}

/* After — trigger-anchored origin, scale(0.95), Apple ease-out, explicit properties, < 250ms */
.dropdown {
  transform-origin: var(--transform-origin, top right);
  opacity: 0;
  transform: scale(0.95);
  transition:
    transform 180ms var(--ease-apple-out),
    opacity 150ms var(--ease-apple-out);
}
.dropdown[data-open="true"] {
  opacity: 1;
  transform: scale(1);
}
```

---

## 6. Button Press & Touch Hover Gating

```css
/* Before — no press feedback, sticky hover transform on touch devices, transition: all */
.btn { transition: all 300ms ease; }
.btn:hover { transform: translateY(-3px); }

/* After — instant 0.96 press on pointer-down, hover gated to fine pointers */
.btn {
  min-height: 44px;
  touch-action: manipulation;
  transition:
    transform 150ms var(--ease-apple-out),
    background-color 150ms var(--ease-apple-out);
}
.btn:active:not(:disabled) { transform: scale(0.96); }
@media (hover: hover) and (pointer: fine) {
  .btn:hover:not(:disabled) { background-color: var(--brand-action-hover); }
}
```

---

## 7. Form Validation & Inline Errors

| Before | After | Why |
| --- | --- | --- |
| Alert banner only at top of page, `placeholder="Enter email..."`, `onPaste={e => e.preventDefault()}`, disabled submit button with no hint | `<label htmlFor>` + `type="email"` + `autoComplete="email"` + `spellCheck={false}` + example placeholder `name@example.com`, paste allowed, inline error right under the field with `aria-live="polite"`, submit stays enabled and focuses first error | Reduces cognitive friction, honors password managers & accessibility |

---

## 8. Numeric KPI / Price Counter

```tsx
// Before — jumping proportional digits + decorative fake sparkline
<div className="text-3xl font-bold">${total.toFixed(2)}</div>

// After — rock-steady tabular numerals + quiet rolling transition
<span className="text-3xl font-semibold tracking-[-0.025em] tabular-nums">
  ${total.toFixed(2)}
</span>
```

---

## 9. Dashboard Header & Status Badges

| Before | After | Why |
| --- | --- | --- |
| Dark gradient banner header + pulsing neon status dots + colored left accent stripe on every card | Light canvas header with crisp page title (`sentence case`), quiet hairline divider, status pill combining **dot/icon + label** (never color alone), pulse reserved exclusively for genuinely live telemetry | Restrained operational clarity beats decorative drama |

---

## 10. Empty State

| Before | After | Why |
| --- | --- | --- |
| `"Oops! Nothing here yet 😅"` inside a dashed box | Crisp outline icon (`1.5px` stroke), plain heading (`"No invoices yet"`), 1-line explanation (`"Created invoices appear here once issued."`), and one clear primary button (`"Create invoice"`) | Calm, honest, immediately actionable—matches `ContentUnavailableView` |

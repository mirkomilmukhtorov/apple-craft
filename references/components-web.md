# Web Component Blueprints (Apple Craft)

Brand-agnostic, production-ready CSS and React/Tailwind patterns for Apple-grade web interfaces. Adapt color tokens (`--brand-action`, `--apple-ink`, `--apple-band`) to each project's brand while keeping geometry, motion, and accessibility contracts intact.

---

## 1. Apple Store Surfaces, Sticky Sub-Nav & Structural CSS

### Sticky Product Sub-Nav (`ac-localnav` pattern)
Locks cleanly at `52px` height with product title on the left, links + single pill CTA on the right, and a hairline that appears only once the page scrolls:

```css
.apple-localnav {
  position: sticky;
  top: 0;
  z-index: 40;
  min-height: 52px;
  background: rgb(255 255 255 / 0.72);
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border-bottom: 1px solid transparent;
  transition: border-color 180ms var(--ease-apple-out), background-color 180ms var(--ease-apple-out);
}
.apple-localnav[data-scrolled="true"] {
  border-bottom-color: oklch(0 0 0 / 0.08);
}
:root[data-theme="dark"] .apple-localnav {
  background: rgb(28 28 30 / 0.76);
}
:root[data-theme="dark"] .apple-localnav[data-scrolled="true"] {
  border-bottom-color: oklch(1 0 0 / 0.12);
}
```

### Unified Search Pill (with `forced-colors` support)
```css
.apple-search-pill {
  background: var(--apple-control);
  border-radius: var(--radius-pill);
  box-shadow: inset 0 0 0 1px oklch(0 0 0 / 0.05);
  transition:
    background-color 160ms var(--ease-apple-out),
    box-shadow 180ms var(--ease-apple-out);
}
.apple-search-pill:focus-within {
  background: var(--apple-white);
  box-shadow:
    inset 0 0 0 1.5px var(--brand-action),
    0 0 0 4px var(--brand-focus-ring);
}
@media (forced-colors: active) {
  .apple-search-pill:focus-within {
    outline: 2px solid Highlight;
    outline-offset: 2px;
  }
}
```

### Hardware Product Card, Two-Up Bento & iOS Grouped Inset Panel
```css
.apple-product-card {
  background: var(--apple-white);
  border-radius: 1.25rem;
  box-shadow: var(--shadow-apple-card);
  transition: box-shadow 180ms var(--ease-apple-out);
}
@media (hover: hover) and (pointer: fine) {
  .apple-product-card:hover { box-shadow: var(--shadow-apple-card-hover); }
}

.apple-bento-card {
  background: var(--apple-band);
  border-radius: 1.5rem;
  overflow: hidden;
}

.apple-inset-group {
  background: var(--apple-white);
  border-radius: 1.125rem;
  box-shadow: var(--shadow-apple-card);
  overflow: hidden;
}

@media (hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference) {
  .storefront-photo-link { transition: transform 230ms var(--ease-apple-out); }
  .storefront-photo-link img { transition: transform 400ms var(--ease-apple-out); }
  .storefront-photo-link:hover { transform: translateY(-2px); }
  .storefront-photo-link:hover img { transform: scale(1.025); }
}

.showcase-link { text-underline-offset: 0.22em; text-decoration-thickness: 1px; }
.showcase-link:hover { text-decoration-line: underline; text-decoration-color: currentColor; }
@media (hover: hover) and (prefers-reduced-motion: no-preference) {
  .showcase-link-arrow { transition: transform 240ms var(--ease-apple-out); }
  .showcase-link:hover .showcase-link-arrow { transform: translateX(3px); }
}
```

### Apple Curtain Dialog / Global Search Drop
```css
@keyframes apple-curtain-drop {
  from { opacity: 0; transform: translateY(-10px); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes apple-curtain-backdrop {
  from { opacity: 0; }
  to   { opacity: 1; }
}
@keyframes apple-curtain-item-in {
  from { opacity: 0; transform: translateY(6px); }
  to   { opacity: 1; transform: translateY(0); }
}

@media (prefers-reduced-motion: no-preference) {
  .search-panel[open] { animation: apple-curtain-drop 320ms var(--ease-apple-curtain) both; }
  .search-panel[open]::backdrop { animation: apple-curtain-backdrop 320ms var(--ease-apple-curtain) 40ms both; }
  .search-panel[open] .search-curtain-input { animation: apple-curtain-item-in 240ms var(--ease-apple-curtain) 90ms both; }
  .search-panel[open] .search-curtain-item {
    animation: apple-curtain-item-in 240ms var(--ease-apple-curtain) calc(120ms + var(--stagger, 0) * 28ms) both;
  }
}
```

---

## 2. Apple Store Horizontal Snap Shelf (Bleed-Aligned Rail)

Signature `"The latest."` horizontal card shelf: aligns the first card flush with the page container while letting cards scroll cleanly to the viewport edge, hides scrollbars, and shows hover-gated frosted `<` / `>` paddles only when scrollable.

```css
.apple-shelf {
  display: grid;
  grid-auto-flow: column;
  grid-auto-columns: minmax(280px, 340px);
  gap: 20px;
  overflow-x: auto;
  overscroll-behavior-x: contain;
  scroll-snap-type: x mandatory;
  scroll-padding-inline: max(20px, calc((100vw - 1200px) / 2));
  padding-inline: max(20px, calc((100vw - 1200px) / 2));
  padding-block: 8px 20px; /* space for card shadow */
  scrollbar-width: none;
}
.apple-shelf::-webkit-scrollbar { display: none; }
.apple-shelf > * { scroll-snap-align: start; }

/* Frosted circular navigation paddles (desktop pointer only) */
.apple-shelf-paddle {
  display: none;
  width: 44px;
  height: 44px;
  border-radius: 999px;
  background: rgb(232 232 237 / 0.78);
  backdrop-filter: blur(16px);
  box-shadow: var(--shadow-apple-card);
  transition: opacity 180ms var(--ease-apple-out), transform 150ms var(--ease-apple-out);
}
.apple-shelf-paddle:active { transform: scale(0.96); }
@media (hover: hover) and (pointer: fine) {
  .apple-shelf-paddle { display: grid; place-items: center; }
}
```

---

## 3. Feature Card + Quiet `+` Detail Modal (Apple Product Showcase)

Instead of cramming 120 words onto a marketing card, show **one visual + short headline** and place a `44×44px` circular `+` trigger in the bottom-right corner that opens a crisp centered sheet (or bottom sheet on mobile) with the full story:

- Resting card: clean photography/diagram, headline (`text-wrap: balance`), `button[aria-label="More about <feature>"]` (`min-w-11 min-h-11 rounded-full`) in the bottom-right corner with `active:scale-[0.96]`.
- Modal: native `<dialog>` or accessible modal with `overscroll-behavior: contain`, centered `scale(0.95) → 1` + opacity (`240ms var(--ease-apple-out)`), Escape dismissal, and focus restoration back to the `+` button on close.

---

## 4. Draggable iOS-Style Bottom Sheet (Pointer Capture + Momentum + Rubber-Banding)

Combines WWDC 2018 1:1 tracking, `projectMomentum()`, `rubberband()`, and subtle background scale (`scale(0.97)` on the page root while open):

```tsx
'use client';
import { useRef, useState, type PointerEvent, type ReactNode } from 'react';
import { projectMomentum, rubberband } from '../templates/apple-motion';

export function DraggableBottomSheet({
  open,
  onClose,
  title,
  children,
}: {
  open: boolean;
  onClose: () => void;
  title: string;
  children: ReactNode;
}) {
  const sheetRef = useRef<HTMLDivElement | null>(null);
  const drag = useRef({ active: false, startY: 0, lastY: 0, lastTime: 0, velocity: 0, offset: 0 });
  const [dragging, setDragging] = useState(false);

  if (!open) return null;

  const onPointerDown = (e: PointerEvent<HTMLDivElement>) => {
    if (drag.current.active) return; // multi-touch guard
    e.currentTarget.setPointerCapture(e.pointerId);
    drag.current = { active: true, startY: e.clientY, lastY: e.clientY, lastTime: performance.now(), velocity: 0, offset: 0 };
    setDragging(true);
  };

  const onPointerMove = (e: PointerEvent<HTMLDivElement>) => {
    if (!drag.current.active || !sheetRef.current) return;
    const now = performance.now();
    const dt = Math.max(1, now - drag.current.lastTime);
    drag.current.velocity = ((e.clientY - drag.current.lastY) / dt) * 1000; // px/s
    drag.current.lastY = e.clientY;
    drag.current.lastTime = now;

    const rawDelta = e.clientY - drag.current.startY;
    const height = sheetRef.current.offsetHeight || 400;
    // Direct 1:1 downward; progressive rubber-banding upward past top stop
    const offset = rawDelta >= 0 ? rawDelta : rubberband(rawDelta, height, 0.35);
    drag.current.offset = offset;
    // Update transform directly on element — never mutate an inherited CSS variable
    sheetRef.current.style.transform = `translateY(${offset}px)`;
  };

  const onPointerUp = () => {
    if (!drag.current.active || !sheetRef.current) return;
    const { offset, velocity } = drag.current;
    const height = sheetRef.current.offsetHeight || 400;
    drag.current.active = false;
    setDragging(false);

    const projected = offset + projectMomentum(velocity, 0.99);
    const shouldDismiss = projected > height * 0.38 || velocity > 110;
    if (shouldDismiss) {
      onClose();
    } else {
      sheetRef.current.style.transform = 'translateY(0px)';
    }
  };

  return (
    <div role="dialog" aria-modal="true" aria-label={title} className="fixed inset-0 z-50 flex items-end justify-center">
      <button type="button" aria-label="Close" onClick={onClose} className="fixed inset-0 bg-black/35" />
      <div
        ref={sheetRef}
        className={`relative z-10 max-h-[88dvh] w-full max-w-lg overflow-y-auto overscroll-contain rounded-t-3xl bg-[var(--apple-white)] p-6 shadow-[var(--shadow-apple-float)] ${
          dragging ? '' : 'transition-transform duration-300 ease-[cubic-bezier(0.32,0.72,0,1)]'
        }`}
      >
        <div
          onPointerDown={onPointerDown}
          onPointerMove={onPointerMove}
          onPointerUp={onPointerUp}
          onPointerCancel={onPointerUp}
          className="mx-auto -mt-2 mb-4 flex h-8 w-full cursor-grab touch-none items-center justify-center active:cursor-grabbing"
        >
          <span aria-hidden="true" className="h-1.5 w-10 rounded-full bg-black/15 dark:bg-white/20" />
        </div>
        {children}
      </div>
    </div>
  );
}
```

---

## 5. iOS Tactile Switch & Quantity Stepper

### Tactile Switch (with press knob stretch)
```css
.apple-switch {
  position: relative;
  width: 51px;
  height: 31px;
  border-radius: 999px;
  background: oklch(0 0 0 / 0.14);
  transition: background-color 200ms var(--ease-apple-out);
  cursor: pointer;
}
.apple-switch[aria-checked="true"] { background: var(--brand-action); }
.apple-switch::after {
  content: "";
  position: absolute;
  top: 2px;
  left: 2px;
  width: 27px;
  height: 27px;
  border-radius: 999px;
  background: #ffffff;
  box-shadow: 0 2px 6px oklch(0 0 0 / 0.18), 0 0 0 0.5px oklch(0 0 0 / 0.06);
  transition: transform 220ms var(--ease-apple-out), width 140ms var(--ease-apple-out);
}
.apple-switch:active::after { width: 32px; } /* subtle Apple UISwitch thumb stretch */
.apple-switch[aria-checked="true"]::after { transform: translateX(20px); }
.apple-switch[aria-checked="true"]:active::after { transform: translateX(15px); }
```

### Quantity Stepper Contract
- Outer container: `inline-flex items-center rounded-lg bg-[var(--apple-white)] p-1` with `1px` essential boundary (`>= 3:1` contrast).
- `-` and `+` buttons: **`44×44px` hit areas** (even if the painted glyph is `16px`), `active:scale-[0.96]`.
- At minimum (`1`) when line removal is allowed: cross-fade minus icon → trash icon (`scale 0.25 → 1`, `blur 4px → 0`, `bounce: 0`) and update `aria-label="Remove item"`.
- Numeric readout: `tabular-nums` (optionally wrapped in `RollingNumber`).

---

## 6. Swatch Selector & Sticky Spec Comparison Matrix

### Color Swatch Dots (Double-Ring Selection)
```css
.apple-swatch {
  position: relative;
  width: 28px;
  height: 28px;
  border-radius: 999px;
  box-shadow: inset 0 1px 2px oklch(0 0 0 / 0.22); /* realistic recessed finish */
  cursor: pointer;
}
/* 44x44px hit target without inflating visual dot */
.apple-swatch::before {
  content: "";
  position: absolute;
  inset: -8px;
}
.apple-swatch[aria-checked="true"] {
  outline: 2px solid var(--brand-action);
  outline-offset: 3px;
}
```

### Spec Comparison Grid
- Sticky product header row (`position: sticky; top: 52px; background: var(--apple-white)`), clean `1px solid var(--apple-hair)` horizontal dividers only (zero vertical cell borders, zero zebra striping), `tabular-nums` on every spec figure, and mobile 2-column selector dropdowns instead of cramping 4 columns into `375px`.

---

## 7. Apple `.tabnav` Segmented Pill Tabs (React + Motion)

Frosted `#e8e8ed` platter, sliding indicator (`320ms` `cubic-bezier(0.33, 1, 0.68, 1)`), roving `ArrowLeft`/`ArrowRight`/`Home`/`End` keyboard nav, `active:scale-[0.97]`, reduced-motion instant fallback.

```tsx
'use client';
import { useId, useRef, type KeyboardEvent, type ReactNode } from 'react';
import { m, useReducedMotion } from 'motion/react';

const TABNAV_TRANSITION = { type: 'tween' as const, duration: 0.32, ease: [0.33, 1, 0.68, 1] as const };

export function SegmentedPillTabs<T extends string>({
  items, value, onChange, ariaLabel, layoutGroupId,
}: {
  items: readonly { id: T; label: string; icon?: ReactNode }[];
  value: T;
  onChange: (next: T) => void;
  ariaLabel: string;
  layoutGroupId?: string;
}) {
  const autoId = useId();
  const groupId = layoutGroupId ?? `segmented-pill-${autoId}`;
  const reducedMotion = useReducedMotion();
  const refs = useRef<Array<HTMLButtonElement | null>>([]);

  const onKeyDown = (e: KeyboardEvent<HTMLButtonElement>, i: number) => {
    const next =
      e.key === 'ArrowRight' ? (i + 1) % items.length :
      e.key === 'ArrowLeft'  ? (i - 1 + items.length) % items.length :
      e.key === 'Home'       ? 0 :
      e.key === 'End'        ? items.length - 1 : -1;
    if (next < 0) return;
    e.preventDefault();
    onChange(items[next].id);
    refs.current[next]?.focus();
  };

  return (
    <div
      role="tablist"
      aria-label={ariaLabel}
      className="inline-flex max-w-full flex-wrap items-center gap-1 rounded-2xl bg-[#e8e8ed]/85 p-1 backdrop-blur-md sm:rounded-full dark:bg-white/10"
    >
      {items.map((item, i) => {
        const selected = item.id === value;
        return (
          <button
            key={item.id}
            ref={(el) => { refs.current[i] = el; }}
            role="tab"
            type="button"
            aria-selected={selected}
            tabIndex={selected ? 0 : -1}
            onClick={() => onChange(item.id)}
            onKeyDown={(e) => onKeyDown(e, i)}
            className={`relative inline-flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-xl px-4 py-2 text-sm font-medium transition-[color,transform] duration-150 active:scale-[0.97] focus-visible:outline-2 focus-visible:outline-offset-2 sm:rounded-full ${
              selected ? 'text-white dark:text-black' : 'text-neutral-600 hover:text-neutral-950 dark:text-neutral-300'
            }`}
          >
            {selected && (
              <m.span
                layoutId={groupId}
                aria-hidden="true"
                className="absolute inset-0 rounded-xl bg-neutral-950 shadow-sm sm:rounded-full dark:bg-white"
                transition={reducedMotion ? { duration: 0 } : TABNAV_TRANSITION}
              />
            )}
            {item.icon && <span className="relative z-10 inline-flex shrink-0">{item.icon}</span>}
            <span className="relative z-10 leading-tight sm:whitespace-nowrap">{item.label}</span>
          </button>
        );
      })}
    </div>
  );
}
```

---

## 8. Hairline Disclosure Accordion, Rolling Number & Selectable Chip

### Hairline Disclosure Accordion (`grid-rows` + `inert`)
```tsx
'use client';
import { useId, useState } from 'react';
import { Plus } from 'lucide-react';

export function DisclosureAccordion({
  items, defaultOpenIndex = 0,
}: {
  items: readonly { question: string; answer: string }[];
  defaultOpenIndex?: number | null;
}) {
  const baseId = useId();
  const [openIndex, setOpenIndex] = useState<number | null>(defaultOpenIndex);

  return (
    <div className="border-t border-[#e8e8ec] dark:border-white/10">
      {items.map((item, i) => {
        const expanded = openIndex === i;
        const btnId = `${baseId}-q-${i}`;
        const panelId = `${baseId}-a-${i}`;
        return (
          <div key={item.question} className="border-b border-[#e8e8ec] dark:border-white/10">
            <h3>
              <button
                id={btnId}
                type="button"
                aria-expanded={expanded}
                aria-controls={panelId}
                onClick={() => setOpenIndex(expanded ? null : i)}
                className="flex min-h-14 w-full cursor-pointer items-center justify-between gap-6 py-4 text-left text-base font-medium tracking-[-0.012em] transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2"
              >
                <span>{item.question}</span>
                <Plus
                  size={18}
                  aria-hidden="true"
                  className={`shrink-0 text-neutral-500 transition-transform duration-300 ease-[cubic-bezier(0.33,1,0.68,1)] motion-reduce:transition-none ${
                    expanded ? 'rotate-45 text-neutral-950 dark:text-white' : ''
                  }`}
                />
              </button>
            </h3>
            <div
              id={panelId}
              role="region"
              aria-labelledby={btnId}
              aria-hidden={!expanded}
              inert={!expanded}
              className={`grid transition-[grid-template-rows,opacity] duration-300 ease-[cubic-bezier(0.33,1,0.68,1)] motion-reduce:transition-none ${
                expanded ? 'grid-rows-[1fr] opacity-100' : 'grid-rows-[0fr] opacity-0'
              }`}
            >
              <div className="overflow-hidden">
                <p className="max-w-xl pb-5 pr-8 text-[0.9375rem] leading-relaxed text-neutral-600 text-pretty dark:text-neutral-300">
                  {item.answer}
                </p>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
```

### Per-Digit Rolling Number (`tabular-nums`)
```tsx
'use client';
import { useState } from 'react';
import { AnimatePresence, m, useReducedMotion } from 'motion/react';

const DIGIT_SPRING = { type: 'spring' as const, duration: 0.28, bounce: 0 };

export function RollingNumber({ formatted, numeric, className = '' }: {
  formatted: string; numeric?: number; className?: string;
}) {
  const reducedMotion = useReducedMotion();
  const parsed = numeric ?? Number(formatted.replace(/[^\d.-]/g, ''));
  const [tracked, setTracked] = useState({ value: parsed, direction: 1 });
  if (!Object.is(tracked.value, parsed)) {
    setTracked({ value: parsed, direction: parsed >= tracked.value ? 1 : -1 });
  }
  if (reducedMotion) return <span className={`tabular-nums ${className}`}>{formatted}</span>;

  const chars = Array.from(formatted);
  const lastIdx = chars.length - 1;
  return (
    <span className={`inline-flex items-baseline tabular-nums ${className}`}>
      <span className="sr-only">{formatted}</span>
      <span aria-hidden="true" className="inline-flex items-baseline">
        {chars.map((char, i) => {
          if (char < '0' || char > '9') return <span key={`sep-${i}`} className="whitespace-pre">{char}</span>;
          const delay = Math.min(0.06, (lastIdx - i) * 0.012);
          return (
            <span key={`slot-${chars.length - i}`} className="relative inline-flex overflow-hidden align-bottom">
              <AnimatePresence mode="popLayout" initial={false} custom={tracked.direction}>
                <m.span
                  key={`${char}-${chars.length - i}`}
                  custom={tracked.direction}
                  variants={{
                    enter: (d: number) => ({ y: `${d * 70}%`, opacity: 0 }),
                    center: { y: '0%', opacity: 1 },
                    exit: (d: number) => ({ y: `${d * -70}%`, opacity: 0 }),
                  }}
                  initial="enter" animate="center" exit="exit"
                  transition={{ ...DIGIT_SPRING, delay }}
                  className="inline-block"
                >
                  {char}
                </m.span>
              </AnimatePresence>
            </span>
          );
        })}
      </span>
    </span>
  );
}
```

### Selectable Filter Chip (`44px` Touch Target)
```tsx
'use client';
import { AnimatePresence, m, useReducedMotion } from 'motion/react';
import { Check } from 'lucide-react';

export function SelectableChip({
  label, selected, onClick, disabled = false,
}: {
  label: string; selected: boolean; onClick: () => void; disabled?: boolean;
}) {
  const reducedMotion = useReducedMotion();
  return (
    <m.button
      type="button" aria-pressed={selected} disabled={disabled} onClick={onClick}
      whileTap={reducedMotion || disabled ? undefined : { scale: 0.96 }}
      transition={{ type: 'spring', duration: 0.22, bounce: 0 }}
      className={`inline-flex min-h-11 cursor-pointer items-center justify-center gap-1.5 rounded-full px-3.5 py-2 text-xs transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 disabled:opacity-55 ${
        selected
          ? 'bg-neutral-950 font-semibold text-white dark:bg-white dark:text-neutral-950'
          : 'bg-[#f5f5f7] font-medium text-neutral-700 hover:bg-[#ececf0] hover:text-neutral-950 dark:bg-white/10 dark:text-neutral-200'
      }`}
    >
      <span className="whitespace-nowrap">{label}</span>
      <AnimatePresence initial={false}>
        {selected && (
          <m.span
            aria-hidden="true"
            initial={reducedMotion ? false : { width: 0, opacity: 0, scale: 0.85 }}
            animate={{ width: 16, opacity: 1, scale: 1 }}
            exit={reducedMotion ? undefined : { width: 0, opacity: 0, scale: 0.85 }}
            transition={reducedMotion ? { duration: 0 } : { type: 'spring', duration: 0.26, bounce: 0 }}
            className="flex h-4 w-4 shrink-0 items-center justify-center overflow-hidden rounded-full bg-white/20"
          >
            <Check size={10} strokeWidth={2.25} />
          </m.span>
        )}
      </AnimatePresence>
    </m.button>
  );
}
```

---

## 9. Floating Gallery Pill (`Play/Pause` + Timed Progress Dots)

Signature `apple.com` floating pill anchored below product-highlight galleries, using verified live scrim tokens (`rgba(210, 210, 215, 0.64)` light / `rgba(66, 66, 69, 0.72)` dark + `blur(20px)`, with solid `prefers-reduced-transparency` fallbacks):

```css
.apple-gallery-controls {
  display: inline-flex;
  align-items: center;
  gap: 12px;
}

.apple-dotnav-pill,
.apple-play-pill {
  height: 56px;
  border-radius: 999px;
  background: rgba(210, 210, 215, 0.64);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
}

.apple-play-pill {
  width: 56px;
  border: 0;
  display: grid;
  place-items: center;
  color: rgb(29 29 31);
  cursor: pointer;
  transition: transform 150ms var(--ease-apple-out), background-color 180ms var(--ease-apple-curtain);
}
.apple-play-pill:active { transform: scale(0.96); }

.apple-dotnav-pill {
  display: inline-flex;
  align-items: center;
  gap: 0;
  padding: 0 8px;
}

/* Each dot button owns a true 44x44px hit target around its 8px -> 48px visual track */
.apple-dot {
  min-width: 44px;
  min-height: 44px;
  padding: 0 8px;
  border: 0;
  background: transparent;
  display: grid;
  place-items: center;
  cursor: pointer;
}
.apple-dot-track {
  position: relative;
  display: block;
  width: 8px;
  height: 8px;
  border-radius: 999px;
  background: rgba(0, 0, 0, 0.42);
  overflow: hidden;
  transition: width 320ms var(--ease-apple-curtain), background-color 200ms var(--ease-apple-curtain);
}
.apple-dot[aria-selected="true"] .apple-dot-track { width: 48px; }
.apple-dot-progress {
  position: absolute;
  inset: 0;
  background: rgb(0, 0, 0);
  transform-origin: left center;
  transform: scaleX(var(--progress, 0));
}

:root[data-theme="dark"] .apple-dotnav-pill,
:root[data-theme="dark"] .apple-play-pill {
  background: rgba(66, 66, 69, 0.72);
  color: #ffffff;
}
:root[data-theme="dark"] .apple-dot-track { background: rgba(255, 255, 255, 0.40); }
:root[data-theme="dark"] .apple-dot-progress { background: #ffffff; }

@media (prefers-reduced-transparency: reduce) {
  .apple-dotnav-pill, .apple-play-pill {
    background: rgb(232, 232, 237);
    backdrop-filter: none;
    -webkit-backdrop-filter: none;
  }
  :root[data-theme="dark"] .apple-dotnav-pill,
  :root[data-theme="dark"] .apple-play-pill {
    background: rgb(51, 51, 54);
  }
}
```

Always pause auto-advance under `prefers-reduced-motion: reduce` and when the user manually clicks a dot.

---

## 10. Sticky Split Product Configurator (`Buy` Page Pattern)

Left column (`~62%`) holds a sticky rounded (`18px` / `28px`) media showcase; right column (`~38%`) scrolls through structured option groups (`Model`, `Finish`, `Storage`) with `12px` selectable option tiles and dimmed upcoming steps:

```css
.apple-configurator {
  display: grid;
  grid-template-columns: minmax(0, 1.55fr) minmax(300px, 1fr);
  gap: clamp(24px, 4vw, 56px);
  align-items: start;
}
@media (max-width: 1023px) {
  .apple-configurator { grid-template-columns: 1fr; }
}

.apple-configurator-stage {
  position: sticky;
  top: 76px; /* clears 52px sticky localnav + 24px air */
  border-radius: var(--radius-store-card, 18px);
  background: var(--apple-band);
  overflow: hidden;
  outline: 1px solid var(--outline-image);
  outline-offset: -1px;
}

.apple-option-tile {
  width: 100%;
  min-height: 74px;
  padding: 16px;
  border-radius: 12px;
  border: 1px solid oklch(0 0 0 / 0.16);
  background: var(--apple-white);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  text-align: left;
  cursor: pointer;
  transition: border-color 150ms var(--ease-apple-out), box-shadow 150ms var(--ease-apple-out);
}
.apple-option-tile[aria-checked="true"] {
  border-color: var(--brand-action);
  box-shadow: inset 0 0 0 1px var(--brand-action);
}
.apple-configurator-step[data-locked="true"] {
  opacity: 0.42;
  transition: opacity 240ms var(--ease-apple-curtain);
}
```

Pair with a sticky bottom summary bar (`backdrop-filter: var(--blur-bar)`) showing the live tabular price and single primary commit button.

---

## 11. Apple Directory Footer & Legal Hairline Strip

Matches `ac-globalfooter`: `#f5f5f7` light / `#1d1d1f` dark ground, `980px` max-width column, `12px` typography (`lh 1.33`, `ls -0.01em`), breadcrumb header, 5 balanced directory columns collapsing into `<details>` accordions at `<= 833px`, and a clean legal strip:

```css
.apple-footer {
  background: var(--apple-band);
  color: oklch(0 0 0 / 0.56);
  font-size: 12px;
  line-height: 1.333;
  letter-spacing: -0.01em;
}
:root[data-theme="dark"] .apple-footer {
  background: #1d1d1f;
  color: oklch(1 0 0 / 0.56);
}
.apple-footer-inner {
  max-width: 980px;
  margin-inline: auto;
  padding: 24px 22px 28px;
}
.apple-footer-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 20px;
  padding-block: 20px;
  border-top: 1px solid var(--apple-hair);
  border-bottom: 1px solid var(--apple-hair);
}
@media (max-width: 833px) {
  .apple-footer-grid { grid-template-columns: 1fr; gap: 0; }
}
.apple-footer a {
  color: oklch(0 0 0 / 0.72);
  text-decoration: none;
}
:root[data-theme="dark"] .apple-footer a { color: oklch(1 0 0 / 0.80); }
.apple-footer a:hover { text-decoration: underline; }
```

---

## 12. Hydration-Safe Scroll Reveal & Zero-CLS Action Button

- **Hydration-Safe `MotionReveal`:** Render SSR HTML at full `opacity: 1`. Only after hydration + `IntersectionObserver` confirms an element sits below the viewport does it hide (`y: 12px` desktop / `7px` phone, `0.985` media scale). Never nest reveals, never wrap sticky chrome/footers, attach one shared passive `scroll` + `scrollend` fallback sweep so fast flings never strand a section at `opacity: 0`, and bypass under reduced motion.
- **Zero-CLS Server-Confirmed Button:** Stack `idle`, `loading`, and `confirmed` labels in the same CSS grid cell (`grid-area: 1 / 1`) so width and height stay locked across states. Crossfade via `opacity`/`transform` (`180–240ms`), expose only the active label to assistive tech, and expire confirmations in state so scrolling never replays stale receipts.

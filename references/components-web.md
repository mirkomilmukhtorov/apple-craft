# Web Component Blueprints (Apple Craft)

Brand-agnostic, production-ready CSS and React/Tailwind patterns for Apple-grade web interfaces. Adapt color tokens (`--brand-action`, `--apple-ink`, `--apple-band`) to each project's brand while keeping geometry, motion, and accessibility contracts intact.

---

## 1. Apple Store Surfaces & Structural CSS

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
/* Product card: layered transparent shadow instead of flat border */
.apple-product-card {
  background: var(--apple-white);
  border-radius: 1.25rem;
  box-shadow: var(--shadow-apple-card);
  transition: box-shadow 180ms var(--ease-apple-out);
}
@media (hover: hover) and (pointer: fine) {
  .apple-product-card:hover {
    box-shadow: var(--shadow-apple-card-hover);
  }
}

/* Two-up architectural editorial bento card */
.apple-bento-card {
  background: var(--apple-band);
  border-radius: 1.5rem;
  overflow: hidden;
}

/* iOS / Apple Account grouped inset settings panel */
.apple-inset-group {
  background: var(--apple-white);
  border-radius: 1.125rem;
  box-shadow: var(--shadow-apple-card);
  overflow: hidden;
}

/* Subtle photo link lift + inner image zoom (hover-capable pointers only) */
@media (hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference) {
  .storefront-photo-link { transition: transform 230ms var(--ease-apple-out); }
  .storefront-photo-link img { transition: transform 400ms var(--ease-apple-out); }
  .storefront-photo-link:hover { transform: translateY(-2px); }
  .storefront-photo-link:hover img { transform: scale(1.025); }
}

/* Showcase inline link: arrow travels 3px on hover, clean underline offset */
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
  .search-panel[open] {
    animation: apple-curtain-drop 320ms var(--ease-apple-curtain) both;
  }
  .search-panel[open]::backdrop {
    animation: apple-curtain-backdrop 320ms var(--ease-apple-curtain) 40ms both;
  }
  .search-panel[open] .search-curtain-input {
    animation: apple-curtain-item-in 240ms var(--ease-apple-curtain) 90ms both;
  }
  .search-panel[open] .search-curtain-item {
    animation: apple-curtain-item-in 240ms var(--ease-apple-curtain) calc(120ms + var(--stagger, 0) * 28ms) both;
  }
}
```

---

## 2. Apple `.tabnav` Segmented Pill Tabs (React + Motion)

Features: frosted `#e8e8ed` platter, sliding active indicator (`320ms` `cubic-bezier(0.33, 1, 0.68, 1)`), roving `ArrowLeft`/`ArrowRight`/`Home`/`End` keyboard nav, tactile `active:scale-[0.97]`, full reduced-motion instant fallback.

```tsx
'use client';
import { useId, useRef, type KeyboardEvent, type ReactNode } from 'react';
import { m, useReducedMotion } from 'motion/react'; // or 'framer-motion'

const TABNAV_TRANSITION = { type: 'tween' as const, duration: 0.32, ease: [0.33, 1, 0.68, 1] as const };

export interface SegmentedTabItem<T extends string = string> {
  id: T;
  label: string;
  icon?: ReactNode;
}

export function SegmentedPillTabs<T extends string>({
  items,
  value,
  onChange,
  ariaLabel,
  layoutGroupId,
}: {
  items: readonly SegmentedTabItem<T>[];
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

## 3. Hairline Disclosure Accordion (Zero-JS-Height, `inert` Collapsed Panel)

Uses GPU-friendly `grid-template-rows` + opacity, rotating `+` glyph (`45deg` → `×`), semantic `role="region"`, and `inert` so collapsed links/controls cannot trap keyboard focus.

```tsx
'use client';
import { useId, useState } from 'react';
import { Plus } from 'lucide-react';

export function DisclosureAccordion({
  items,
  defaultOpenIndex = 0,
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

---

## 4. Per-Digit Rolling Number / Currency Odometer (`tabular-nums`)

Keeps separators/currency units rock-steady, rolls digits directionally (ones place lands first), provides an accessible `.sr-only` string, and renders static text under reduced motion.

```tsx
'use client';
import { useState } from 'react';
import { AnimatePresence, m, useReducedMotion } from 'motion/react';

const DIGIT_SPRING = { type: 'spring' as const, duration: 0.28, bounce: 0 };

export function RollingNumber({ formatted, numeric, className = '' }: {
  formatted: string;
  numeric?: number;
  className?: string;
}) {
  const reducedMotion = useReducedMotion();
  const parsed = numeric ?? Number(formatted.replace(/[^\d.-]/g, ''));
  const [tracked, setTracked] = useState({ value: parsed, direction: 1 });

  if (!Object.is(tracked.value, parsed)) {
    setTracked({ value: parsed, direction: parsed >= tracked.value ? 1 : -1 });
  }

  if (reducedMotion) {
    return <span className={`tabular-nums ${className}`}>{formatted}</span>;
  }

  const chars = Array.from(formatted);
  const lastIdx = chars.length - 1;

  return (
    <span className={`inline-flex items-baseline tabular-nums ${className}`}>
      <span className="sr-only">{formatted}</span>
      <span aria-hidden="true" className="inline-flex items-baseline">
        {chars.map((char, i) => {
          if (char < '0' || char > '9') {
            return <span key={`sep-${i}`} className="whitespace-pre">{char}</span>;
          }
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
                  initial="enter"
                  animate="center"
                  exit="exit"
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

---

## 5. Selectable Filter Chip (`44px` Touch Target + Spring Checkmark)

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
      type="button"
      aria-pressed={selected}
      disabled={disabled}
      onClick={onClick}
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

## 6. Hydration-Safe Scroll Reveal Contract (`MotionReveal` Pattern)

Never let SSR content flash invisible or get stranded at `opacity: 0` after fast scrolling or anchor jumps:
1. **Visible by default on SSR:** Initial render outputs full `opacity: 1`. Only after hydration + motion features load + `IntersectionObserver` confirms an element is still below the viewport does it enter a `hidden` phase (`y: 12px` desktop / `7px` phone, or `scale: 0.985` for media).
2. **Never nest reveals** (`[data-motion-reveal] [data-motion-reveal]` must be zero), and never wrap sticky headers, nav bars, or footers.
3. **Passive scroll-settle sweep:** Attach one shared passive `scroll` + `scrollend` fallback sweep (120ms debounce) that checks `getBoundingClientRect()` on any still-hidden reveal so fast flings or heavy map/WebGL frames can never leave a section stuck invisible.
4. **Once-only & reduced-motion bypass:** Disconnect observer immediately after reveal; skip straight to resting state when `prefers-reduced-motion: reduce`.

---

## 7. Server-Confirmed Action Button (Zero Layout Shift)

Keep `idle`, `loading`, and `confirmed` labels stacked inside the **same CSS grid cell** (`grid-area: 1 / 1`) so the button reserves the width/height of the widest state and never jumps horizontally when clicked. Crossfade via `opacity` + `transform` (`180–240ms`), announce only the active label to screen readers, and expire confirmation receipts in state so scrolling never replays old confirmations.

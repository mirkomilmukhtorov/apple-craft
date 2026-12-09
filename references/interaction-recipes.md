# Deep Interaction & Gesture Recipes

Production-ready implementations of the seven micro-interactions and physics mechanics that separate genuinely Apple-caliber interfaces from surface-level imitations. Every recipe honors interruptibility, compositor-only properties, keyboard access, and `prefers-reduced-motion`.

---

## 1. Clip-Path Seamless Tab Highlight (Zero Text-Color Seam)

When an active pill slides across labels, timing each label's `color` transition to match the pill always creates an awkward overlap frame. Instead, render a duplicate active layer styled with the active pill/text color and animate `clip-path: inset(...)` so the color transition is pixel-exact on every frame:

```css
.clip-tabs {
  position: relative;
  display: inline-flex;
  padding: 4px;
  border-radius: 999px;
  background: var(--apple-control);
}

.clip-tabs-layer {
  display: inline-flex;
  align-items: center;
  gap: 2px;
}

.clip-tabs-active-layer {
  position: absolute;
  inset: 4px;
  border-radius: 999px;
  background: var(--apple-ink);
  color: var(--apple-white);
  pointer-events: none;
  /* Updated via JS: inset(0 <right>% 0 <left>% round 999px) */
  transition: clip-path 300ms var(--ease-apple-out);
}

.clip-tabs button {
  min-height: 40px;
  padding: 0 16px;
  border: 0;
  background: transparent;
  color: var(--apple-muted);
  font-weight: 500;
  cursor: pointer;
}

@media (prefers-reduced-motion: reduce) {
  .clip-tabs-active-layer { transition: none; }
}
```

```ts
export function updateClipTabs(container: HTMLElement, activeLayer: HTMLElement, activeBtn: HTMLElement) {
  const totalW = Math.max(1, container.clientWidth - 8);
  const left = ((activeBtn.offsetLeft - 4) / totalW) * 100;
  const right = Math.max(0, 100 - ((activeBtn.offsetLeft - 4 + activeBtn.offsetWidth) / totalW) * 100);
  activeLayer.style.clipPath = `inset(0 ${right.toFixed(2)}% 0 ${left.toFixed(2)}% round 999px)`;
}
```

---

## 2. Origin-Aware Popover & Context Menu (Never Center-Scale)

Popovers, dropdowns, and context menus must scale out of the control that triggered them (`transform-origin` anchored to the trigger corner), while centered modals stay at `center`:

```ts
export interface PopoverPlacement {
  top: number;
  left: number;
  transformOrigin: string;
}

export function computePopoverPlacement(
  trigger: DOMRect,
  panel: { width: number; height: number },
  viewport: { width: number; height: number },
  gap = 8,
): PopoverPlacement {
  const openAbove = trigger.bottom + gap + panel.height > viewport.height - 12 && trigger.top > panel.height + gap;
  const alignRight = trigger.left + panel.width > viewport.width - 12;

  const top = openAbove ? trigger.top - gap - panel.height : trigger.bottom + gap;
  const left = alignRight
    ? Math.max(12, trigger.right - panel.width)
    : Math.min(viewport.width - panel.width - 12, Math.max(12, trigger.left));

  const originX = alignRight ? 'right' : 'left';
  const originY = openAbove ? 'bottom' : 'top';
  return { top, left, transformOrigin: `${originY} ${originX}` };
}
```

```css
.apple-popover {
  opacity: 0;
  transform: scale(0.95);
  transition:
    transform 180ms var(--ease-apple-out),
    opacity 140ms var(--ease-apple-out);
}
.apple-popover[data-open="true"] {
  opacity: 1;
  transform: scale(1);
}
```

---

## 3. Instant Subsequent Tooltip Group (Warm Grace Window)

First tooltip waits `400ms` to prevent accidental hover noise. Once open, hovering sibling icons switches **instantly (`0ms` delay, `0ms` duration)** until the pointer leaves all targets for `300ms`:

```ts
export class TooltipGroupController {
  private isWarm = false;
  private openTimer: number | null = null;
  private coolTimer: number | null = null;

  enter(show: (instant: boolean) => void) {
    if (this.coolTimer) {
      window.clearTimeout(this.coolTimer);
      this.coolTimer = null;
    }
    if (this.isWarm) {
      show(true); // data-instant="true" -> transition-duration: 0ms
      return;
    }
    this.openTimer = window.setTimeout(() => {
      this.isWarm = true;
      show(false);
    }, 400);
  }

  leave(hide: () => void) {
    if (this.openTimer) {
      window.clearTimeout(this.openTimer);
      this.openTimer = null;
    }
    hide();
    this.coolTimer = window.setTimeout(() => {
      this.isWarm = false;
    }, 300);
  }
}
```

```css
.apple-tooltip {
  opacity: 0;
  transform: scale(0.97);
  transition: transform 125ms var(--ease-apple-out), opacity 125ms var(--ease-apple-out);
}
.apple-tooltip[data-open="true"] { opacity: 1; transform: scale(1); }
.apple-tooltip[data-instant="true"] { transition-duration: 0ms; }
```

---

## 4. Interruptible Stacked Toasts (Sonner Pattern)

Four invisible craft details make a toast system feel effortless:
1. **Use CSS transitions, never `@keyframes`**, so rapid consecutive toasts smoothly retarget mid-flight.
2. **Bridge inter-toast gaps with an invisible `::after`** so hovering across stacked toasts never collapses the stack prematurely.
3. **Pause dismiss timers when `document.hidden === true`** (`visibilitychange`) so users never miss a toast while on another tab.
4. **Support velocity swipe-to-dismiss** (`velocity > 0.11 px/ms`) along the same axis the toast entered.

```css
.apple-toast {
  position: relative;
  transform: translateY(var(--y, 0px)) scale(var(--scale, 1));
  opacity: 1;
  transition: transform 360ms var(--ease-apple-out), opacity 240ms var(--ease-apple-out);
  @starting-style {
    opacity: 0;
    transform: translateY(100%) scale(0.96);
  }
}
/* Invisible gap bridge preserves expanded hover across stacked toasts */
.apple-toast::after {
  content: "";
  position: absolute;
  left: 0;
  right: 0;
  bottom: -14px;
  height: 14px;
}
```

---

## 5. 1:1 Background-Scaling Drawer (iOS Sheet Depth Push)

As a bottom sheet opens or drags, push the underlying page wrapper back proportionally (`scale: 1 → 0.97`, `border-radius: 0 → 12px`, `translateY: 0 → 8px`). Always update `element.style.transform` directly during pointer moves (never mutate an inherited CSS variable on `<body>`!):

```ts
export function applySheetBackdropProgress(wrapper: HTMLElement, progress0to1: number) {
  const p = Math.max(0, Math.min(1, progress0to1));
  const scale = 1 - p * 0.03;
  const radius = p * 12;
  const shiftY = p * 8;
  wrapper.style.transformOrigin = 'top center';
  wrapper.style.transform = `translate3d(0, ${shiftY.toFixed(1)}px, 0) scale(${scale.toFixed(4)})`;
  wrapper.style.borderRadius = `${radius.toFixed(1)}px`;
  wrapper.style.overflow = p > 0 ? 'hidden' : '';
}
```

Reset cleanly (`transform = ''`, `borderRadius = ''`, `overflow = ''`) once the sheet finishes closing so fixed/sticky descendants are never trapped inside a transformed containing block.

---

## 6. Hold-to-Confirm Destructive Button (Asymmetric Timing)

Deliberate linear fill while holding (`1.6s linear`), instant calm snap-back if released early (`200ms var(--ease-apple-out)`), plus full keyboard `Space`/`Enter` hold parity:

```css
.hold-confirm {
  position: relative;
  overflow: hidden;
  min-height: 44px;
  padding: 0 20px;
  border-radius: var(--radius-control);
  transition: transform 150ms var(--ease-apple-out);
}
.hold-confirm:active { transform: scale(0.96); }

.hold-confirm-fill {
  position: absolute;
  inset: 0;
  background: rgb(220 38 38 / 0.18);
  clip-path: inset(0 100% 0 0);
  /* Release: snappy ease-out snap-back */
  transition: clip-path 200ms var(--ease-apple-out);
  pointer-events: none;
}
.hold-confirm[data-holding="true"] .hold-confirm-fill {
  clip-path: inset(0 0 0 0);
  /* Hold: slow, deliberate linear progress */
  transition: clip-path 1600ms linear;
}
```

---

## 7. Mid-Flight Velocity-Preserving Spring Interruption

Never restart an animation from its logical target when a user grabs or reverses mid-flight. Read the live `DOMMatrix` position, preserve current velocity, and re-target the critically damped spring seamlessly:

```ts
export class InterruptibleSpring1D {
  value = 0;
  velocity = 0;
  target = 0;
  private rafId = 0;

  constructor(
    private readonly onFrame: (value: number) => void,
    private readonly stiffness = 280,
    private readonly dampingRatio = 1.0, // 1.0 = critically damped; 0.8 = slight momentum bounce
  ) {}

  /** Grab mid-flight: halt spring and hand off live position to pointer drag. */
  grab(): number {
    cancelAnimationFrame(this.rafId);
    this.rafId = 0;
    this.velocity = 0;
    return this.value;
  }

  /** Set position directly 1:1 during drag. */
  setDirect(nextValue: number) {
    this.value = nextValue;
    this.onFrame(nextValue);
  }

  /** Release or retarget with optional pointer velocity (px/s) — zero velocity brick wall. */
  animateTo(target: number, initialVelocity?: number) {
    this.target = target;
    if (typeof initialVelocity === 'number') this.velocity = initialVelocity;
    if (this.rafId) return; // Already running: seamlessly retargets preserving current velocity!

    const damping = 2 * Math.sqrt(this.stiffness) * this.dampingRatio;
    let last = performance.now();

    const step = (now: number) => {
      const dt = Math.min(0.032, (now - last) / 1000);
      last = now;
      const accel = -this.stiffness * (this.value - this.target) - damping * this.velocity;
      this.velocity += accel * dt;
      this.value += this.velocity * dt;
      this.onFrame(this.value);

      if (Math.abs(this.value - this.target) > 0.2 || Math.abs(this.velocity) > 0.5) {
        this.rafId = requestAnimationFrame(step);
      } else {
        this.value = this.target;
        this.velocity = 0;
        this.rafId = 0;
        this.onFrame(this.target);
      }
    };
    this.rafId = requestAnimationFrame(step);
  }
}
```

---

## 8. 10% Slow-Motion & Physical-Device Inspection Protocol

Before approving any non-trivial interaction:
1. Open Chrome DevTools → **Animations** panel → set playback rate to **10%**.
2. Trigger enter, exit, and **rapid mid-flight reversal** (click open, immediately click close before it settles).
3. Verify: (a) popovers originate from their trigger, (b) no two states awkwardly ghost over each other, (c) zero layout shift (`width`/`height` untouched), (d) velocity carries smoothly through reversal, (e) touch gestures tested on real hardware over USB / local IP with Safari Web Inspector.

# Apple Motion & Fluid Interaction Physics

Unified motion system combining Apple WWDC (*Designing Fluid Interfaces* 2018, *Designing Audio-Haptic Experiences*), verified `apple.com` curves, design-engineering timing rules, and cross-platform Spring presets for Web (`motion/react` / `framer-motion`), SwiftUI, and Jetpack Compose.

---

## 1. The Decision Framework (Before Animating Anything)

### Should this animate at all?
| Interaction frequency | Decision |
| --- | --- |
| **100+ times/day** (keyboard shortcuts, command palettes, rapid switching) | **No animation. Ever.** |
| **Tens of times/day** (table rows, list hovers, dense filter ticks) | Instant or `<= 150ms` opacity/color only |
| **Occasional** (sheets, modals, popovers, toasts, drawers, tabs) | Standard Apple curve or critically damped spring |
| **Rare / first-time** (hero load, onboarding, order confirmation) | One authored moment; never scattered effects |

- Every animation must answer **why**: spatial consistency, state indication, direct tactile feedback, explanation, or preventing jarring layout pop.
- **Motion is never the only channel:** pair every animated transition with a static cue (color, icon, label, or checked state).

### Duration Budget
| Element | Target Duration |
| --- | --- |
| Button / chip press feedback | `100–160ms` |
| Tooltips & micro popovers | `125–200ms` |
| Dropdowns, selects, tab pills | `150–320ms` (`320ms` for `.tabnav` pill) |
| Modals, drawers, curtains, sheets | `240–450ms` |
| Exits vs. enters | **Exit faster & softer than enter** (e.g., enter `250ms`, exit `150–200ms`) |

---

## 2. Official `apple.com` Curves & Custom Easings

Built-in CSS `ease-in` feels sluggish because it delays the first frames—**never use `ease-in` for UI entrances.**

```css
:root {
  /* Verified apple.com cubic-bezier curves */
  --ease-apple-out: cubic-bezier(0.33, 1, 0.68, 1);     /* default reveals, tabnav, micro-transitions */
  --ease-apple-decel: cubic-bezier(0, 0, 0.5, 1);       /* swift deceleration settles */
  --ease-apple-curtain: cubic-bezier(0.4, 0, 0.6, 1);   /* search/menu curtain drop & stagger */
  --ease-apple-drawer: cubic-bezier(0.32, 0.72, 0, 1);  /* iOS-native sheet / drawer slide */

  /* Strong design-engineering variants */
  --ease-out-strong: cubic-bezier(0.23, 1, 0.32, 1);    /* snappy popovers & dropdowns */
  --ease-in-out-strong: cubic-bezier(0.77, 0, 0.175, 1);/* on-screen morphing & clip-path wipes */
}
```

**Easing selection tree:**
- Entering or exiting → `--ease-apple-out` (or `--ease-out-strong`)
- Sheet / bottom drawer → `--ease-apple-drawer`
- Moving/morphing continuously on screen → `--ease-in-out-strong`
- Color / background hover → `ease` (`120–160ms`)
- Constant progress / hold-to-delete bar → `linear`

---

## 3. WWDC Critically Damped Springs (Cross-Platform)

Apple models springs with **two designer parameters** instead of raw mass/stiffness:
- **Damping (`1.0` / `bounce: 0`)**: critically damped, zero overshoot—the default for **almost all UI**.
- **Momentum bounce (`damping ~0.78–0.8` / `bounce: 0.2`)**: reserve strictly for gestures that carried physical velocity (flicked card, thrown PiP, drag release, confirmed cart throw).

### Web (`motion/react` or `framer-motion` with `LazyMotion strict`)

```ts
export const MOTION_EASE = [0.33, 1, 0.68, 1] as const;

export const APPLE_TABNAV_TRANSITION = {
  type: 'tween' as const,
  duration: 0.32,
  ease: MOTION_EASE,
};

export const HERO_TRANSITION = {
  type: 'tween' as const,
  duration: 0.42,
  ease: MOTION_EASE,
};

export const REVEAL_DURATION = 0.44;
export const DESKTOP_TRAVEL_Y = 12;
export const PHONE_TRAVEL_Y = 7;
export const MEDIA_INITIAL_SCALE = 0.985;

/** WWDC critically damped springs (`bounce: 0` default). */
export const MOTION_SPRINGS = {
  tactile:  { type: 'spring' as const, duration: 0.22, bounce: 0 },   // press, chips, switches
  snappy:   { type: 'spring' as const, duration: 0.28, bounce: 0 },   // tabs, toasts, icon swaps
  digit:    { type: 'spring' as const, duration: 0.28, bounce: 0 },   // rolling counters/prices
  panel:    { type: 'spring' as const, duration: 0.34, bounce: 0 },   // disclosures, panels
  track:    { type: 'spring' as const, duration: 0.40, bounce: 0 },   // progress & steppers
  momentum: { type: 'spring' as const, duration: 0.40, bounce: 0.2 }, // flick / drag release ONLY
} as const;

export const REDUCED_INSTANT = { duration: 0 } as const;
```

### SwiftUI (iOS / macOS / visionOS)

```swift
enum AppleMotion {
    static let press    = Animation.spring(response: 0.22, dampingFraction: 1.0)
    static let release  = Animation.spring(response: 0.38, dampingFraction: 1.0)
    static let standard = Animation.spring(response: 0.36, dampingFraction: 1.0)
    static let gentle   = Animation.spring(response: 0.50, dampingFraction: 1.0)
    static let momentum = Animation.spring(response: 0.42, dampingFraction: 0.78) // flicks only
    static let fade     = Animation.easeOut(duration: 0.20)                      // Reduce Motion

    static func resolve(_ animation: Animation, reduceMotion: Bool) -> Animation {
        reduceMotion ? fade : animation
    }
}
```

### Jetpack Compose (Android Parity)

```kotlin
object AppleMotion {
    fun <T> tactileSpring(): SpringSpec<T> = spring(
        dampingRatio = Spring.DampingRatioNoBouncy,
        stiffness = Spring.StiffnessMedium,
    )
    fun <T> snappySpring(): SpringSpec<T> = spring(
        dampingRatio = Spring.DampingRatioNoBouncy,
        stiffness = 460f,
    )
    fun <T> momentumSpring(): SpringSpec<T> = spring(
        dampingRatio = 0.78f,
        stiffness = 420f,
    )
    const val FAST_FADE_MS = 180
    const val STANDARD_FADE_MS = 260
}
// Respect Settings.Global.ANIMATOR_DURATION_SCALE == 0f via snap() or fade
```

---

## 4. Fluid Gesture Physics (WWDC 2018 Translated to Web)

### 1. Kill latency + 1:1 pointer tracking
- Highlight and scale on `pointerdown` / `:active`, never wait for `click`.
- Use `el.setPointerCapture(e.pointerId)` and preserve the **grab offset** (`e.clientY - rect.top`); snapping to center breaks direct manipulation.
- Guard multi-touch (`if (isDragging) return;`) and use ~10px directional hysteresis before locking swipe axis.

### 2. Interruptibility (the #1 rule)
- Always start the next animation from the element's **live presentation value** (current transform), never its logical target.
- Prefer **CSS transitions** or **velocity-preserving springs** over `@keyframes` for anything interactive—keyframes restart from zero when interrupted.
- Decompose 2D motion into independent X and Y springs.

### 3. Velocity Handoff & Apple Momentum Projection
Never snap to the nearest boundary from the release point alone. Project where the flick is heading using Apple's exponential-decay formula, then hand release velocity into the spring:

```ts
// Apple WWDC Designing Fluid Interfaces projection formula
// decelerationRate: 0.998 = natural scroll feel, 0.99 = snappier sheet
export function projectMomentum(initialVelocityPxPerSec: number, decelerationRate = 0.998): number {
  return (initialVelocityPxPerSec / 1000) * decelerationRate / (1 - decelerationRate);
}

// Usage on drag release:
// const projected = currentY + projectMomentum(velocityY);
// const target = nearestSnapPoint(projected);
// animate(el, { y: target }, { type: 'spring', bounce: 0.2, duration: 0.4, velocity: velocityY });

// Quick-flick dismissal rule: dismiss even short drags if velocity > 0.11 px/ms
```

### 4. Rubber-Banding (Soft Boundaries)
Resist progressively past boundaries instead of stopping like a brick wall:

```ts
export function rubberband(overshoot: number, dimension: number, constant = 0.55): number {
  return (overshoot * dimension * constant) / (dimension + constant * Math.abs(overshoot));
}
```

---

## 5. Signature Micro-Interaction Rules

- **Press scale:** `scale(0.96)` (acceptable range `0.96–0.97`, never `< 0.95`) over `150ms` ease-out. Provide a `static` prop/escape hatch when scale would distract.
- **Never animate from `scale(0)`:** Enter dialogs/menus/cards from `scale(0.95)` + `opacity: 0`.
- **Origin-aware popovers:** Anchor dropdowns/menus/tooltips to their trigger via `transform-origin` (keep centered modals at `transform-origin: center`).
- **Symmetric paths:** Enter from right → dismiss to right; rise from bottom → dismiss down.
- **Contextual icon cross-fade (exact recipe):**
  - `scale: 0.25 → 1`, `opacity: 0 → 1`, `filter: blur(4px) → blur(0px)`.
  - With Motion: `{ type: "spring", duration: 0.3, bounce: 0 }` inside `<AnimatePresence initial={false} mode="popLayout">`.
  - Without Motion: keep both icons mounted (one `absolute inset-0`), transition `[opacity,filter,scale]` over `300ms cubic-bezier(0.2, 0, 0, 1)`.
- **Blur to mask awkward state swaps:** Adding `filter: blur(2px)` (never `> 20px`) during a fast label/state crossfade blends two objects into one perceived morph.
- **Instant subsequent tooltips:** Delay the first tooltip to prevent hover accidents, then set `transition-duration: 0ms` (`[data-instant]`) when moving immediately to adjacent toolbar items.
- **Asymmetric hold-to-confirm / destructive actions:** Slow, deliberate linear fill while pressing (`clip-path: inset(0 100% 0 0)` → `inset(0 0 0 0)` over `1.5–2s linear`), snappy `200ms var(--ease-apple-out)` snap-back on release.
- **`@starting-style` for zero-JS CSS entrances:** Use `@starting-style { opacity: 0; transform: translateY(100%); }` for modern CSS enter animations where supported.
- **Skip animation on initial hydration:** Pass `initial={false}` to `<AnimatePresence>` on toggles, tabs, and icon swaps so default states never replay an entrance on first paint.

---

## 6. Performance & Reduced Motion

- **Compositor-only:** Animate `transform`, `opacity`, `clip-path`, and light `filter` only. Never animate `width`, `height`, `top`, `left`, `margin`, or `padding`.
- **Never write `transition: all`:** Always list explicit properties (`transition: transform 160ms var(--ease-apple-out), opacity 160ms var(--ease-apple-out)`).
- **Never mutate inherited CSS variables on drag:** Setting `--swipe-y` on a container forces style recalculation across every child; update `el.style.transform` directly.
- **CSS / WAAPI beat rAF under main-thread load:** Prefer CSS transitions or Web Animations API for predetermined UI animations during route transitions; reserve JS springs for interruptible/gesture-driven UI. With `framer-motion` / `motion`, wrap the app in `<LazyMotion features={loadFeatures} strict>` and use `m.*` components.
- **Use `will-change` only after measuring stutter**—never `will-change: all`.
- **Reduced Motion means gentler, not dead:** Replace travel, springs, and parallax with short opacity fades (`150–200ms`) or instant transitions; preserve status color/icon cues; stop all looping motion.

```css
@media (prefers-reduced-motion: reduce) {
  .sheet, .modal, .reveal {
    transition: opacity 180ms ease !important;
    animation: none !important;
    transform: none !important;
  }
}
```

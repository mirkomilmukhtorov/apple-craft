# Apple Motion & Fluid Interaction Physics

Unified motion system combining Apple WWDC (*Designing Fluid Interfaces* 2018, *Designing Audio-Haptic Experiences*), verified `apple.com` curves, modern CSS scroll-driven & view transitions, haptic/sensory feedback mapping, and cross-platform spring presets for Web, SwiftUI, and Jetpack Compose.

For a ready-to-drop TypeScript module with all curves, springs, `projectMomentum()`, and `rubberband()`, copy [../templates/apple-motion.ts](../templates/apple-motion.ts).

---

## 1. The Decision Framework (Before Animating Anything)

| Interaction frequency | Decision |
| --- | --- |
| **100+ times/day** (keyboard shortcuts, command palettes, rapid switching) | **No animation. Ever.** |
| **Tens of times/day** (table rows, list hovers, dense filter ticks) | Instant or `<= 150ms` opacity/color only |
| **Occasional** (sheets, modals, popovers, toasts, drawers, tabs) | Standard Apple curve or critically damped spring |
| **Rare / first-time** (hero load, onboarding, order confirmation) | One authored moment; never scattered effects |

- Every animation must answer **why**: spatial consistency, state indication, tactile feedback, explanation, or preventing jarring layout pop.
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

**Never use `ease-in` for UI entrances**—delaying the first frames makes the interface feel unresponsive.

```css
:root {
  /* Verified live apple.com cubic-bezier curves (2026) */
  --ease-apple-curtain: cubic-bezier(0.4, 0, 0.6, 1);     /* #1 live apple.com curve: curtains, menus, timed tracks */
  --ease-apple-decel: cubic-bezier(0, 0, 0.5, 1);         /* primary deceleration ease-out */
  --ease-apple-classic: cubic-bezier(0.28, 0.11, 0.32, 1);/* classic Apple nav & scroll settle */
  --ease-apple-swift: cubic-bezier(0, 0, 0.2, 1);         /* swift UI deceleration */
  --ease-apple-out: cubic-bezier(0.33, 1, 0.68, 1);       /* .tabnav sliding pill & crisp reveals */
  --ease-apple-drawer: cubic-bezier(0.32, 0.72, 0, 1);    /* iOS-native sheet / drawer slide */

  /* Strong design-engineering variants */
  --ease-out-strong: cubic-bezier(0.23, 1, 0.32, 1);      /* snappy popovers & dropdowns */
  --ease-in-out-strong: cubic-bezier(0.77, 0, 0.175, 1);  /* on-screen morphing & clip-path wipes */
}
```

**Selection tree:** enter/exit → `--ease-apple-out` · sheet/drawer → `--ease-apple-drawer` · continuous on-screen morph → `--ease-in-out-strong` · color hover → `ease` (`120–160ms`) · progress/hold bar → `linear`.

---

## 3. WWDC Critically Damped Springs (Cross-Platform)

- **Damping `1.0` / `bounce: 0`** (critically damped, zero overshoot): default for **almost all UI**.
- **Momentum bounce (`damping ~0.78–0.8` / `bounce: 0.2`)**: reserve strictly for gestures that carried physical velocity (flicked card, thrown PiP, drag release).

### Web (`motion/react` or `framer-motion` with `LazyMotion strict`)

```ts
export const MOTION_EASE = [0.33, 1, 0.68, 1] as const;
export const APPLE_TABNAV_TRANSITION = { type: 'tween' as const, duration: 0.32, ease: MOTION_EASE };
export const HERO_TRANSITION = { type: 'tween' as const, duration: 0.42, ease: MOTION_EASE };

export const MOTION_SPRINGS = {
  tactile:  { type: 'spring' as const, duration: 0.22, bounce: 0 },   // press, chips, switches
  snappy:   { type: 'spring' as const, duration: 0.28, bounce: 0 },   // tabs, toasts, icon swaps
  digit:    { type: 'spring' as const, duration: 0.28, bounce: 0 },   // rolling counters/prices
  panel:    { type: 'spring' as const, duration: 0.34, bounce: 0 },   // disclosures, panels
  track:    { type: 'spring' as const, duration: 0.40, bounce: 0 },   // progress & steppers
  momentum: { type: 'spring' as const, duration: 0.40, bounce: 0.2 }, // flick / drag release ONLY
} as const;
```

### SwiftUI & Jetpack Compose Parity

```swift
// SwiftUI
enum AppleMotion {
    static let press    = Animation.spring(response: 0.22, dampingFraction: 1.0)
    static let release  = Animation.spring(response: 0.38, dampingFraction: 1.0)
    static let standard = Animation.spring(response: 0.36, dampingFraction: 1.0)
    static let gentle   = Animation.spring(response: 0.50, dampingFraction: 1.0)
    static let momentum = Animation.spring(response: 0.42, dampingFraction: 0.78)
    static let fade     = Animation.easeOut(duration: 0.20)
}
```

```kotlin
// Jetpack Compose (respect Settings.Global.ANIMATOR_DURATION_SCALE == 0f)
object AppleMotion {
    fun <T> tactileSpring(): SpringSpec<T>  = spring(Spring.DampingRatioNoBouncy, Spring.StiffnessMedium)
    fun <T> snappySpring(): SpringSpec<T>   = spring(Spring.DampingRatioNoBouncy, 460f)
    fun <T> momentumSpring(): SpringSpec<T> = spring(0.78f, 420f)
    const val FAST_FADE_MS = 180
    const val STANDARD_FADE_MS = 260
}
```

---

## 4. Fluid Gesture Physics (WWDC 2018 Translated to Web)

1. **Kill latency + 1:1 tracking:** Respond on `pointerdown` / `:active`. Call `el.setPointerCapture(e.pointerId)` and preserve grab offset (`e.clientY - rect.top`). Guard multi-touch and apply `~10px` directional hysteresis.
2. **Interruptibility:** Always animate from the element's live presentation transform. Prefer CSS transitions or velocity-preserving springs over `@keyframes` for interactive UI. Decompose 2D drags into independent X and Y springs.
3. **Velocity handoff & Apple momentum projection:**

```ts
// Apple WWDC exponential-decay projection (decelerationRate: 0.998 normal, 0.99 snappier)
export function projectMomentum(initialVelocityPxPerSec: number, decelerationRate = 0.998): number {
  return (initialVelocityPxPerSec / 1000) * decelerationRate / (1 - decelerationRate);
}

// Progressive resistance past natural boundaries (soft rubber-banding)
export function rubberband(overshoot: number, dimension: number, constant = 0.55): number {
  return (overshoot * dimension * constant) / (dimension + constant * Math.abs(overshoot));
}
```

- Quick-flick dismissal rule: dismiss a sheet/toast even on a short drag if release velocity exceeds `0.11 px/ms` (`110 px/s`) toward the dismiss edge.

---

## 5. Modern Web Scroll-Driven & View Transitions

### Progressive CSS Scroll-Driven Reveals (Zero JS Scroll Listeners)
Use native compositor-driven `animation-timeline: view()` for editorial hardware/product showcases, strictly gated behind `@supports` and `prefers-reduced-motion: no-preference`:

```css
@supports (animation-timeline: view()) {
  @media (prefers-reduced-motion: no-preference) {
    @keyframes apple-scroll-media {
      from {
        opacity: 0.85;
        transform: scale(0.96) translateY(16px);
      }
      to {
        opacity: 1;
        transform: scale(1) translateY(0);
      }
    }

    .apple-scroll-showcase {
      animation: apple-scroll-media linear both;
      animation-timeline: view();
      animation-range: entry 0% cover 32%;
    }
  }
}
```

Rules for scroll-driven motion:
- Never scrub opacity from `0` if it risks leaving tall sections dim—start at `0.85` or keep text visible and scrub only subtle scale (`0.96 → 1`) or `translateY(16px → 0)`.
- Always fall back cleanly to static visible content when unsupported or under `prefers-reduced-motion: reduce`.

### View Transitions API (Card-to-Hero Morphs)
Use `document.startViewTransition()` (or React `<ViewTransition>`) for high-value navigation transitions such as product card → product detail hero:

```css
/* Assign matching view-transition-name ONLY to the active card's image and the detail hero */
.product-hero-morph {
  view-transition-name: active-product-image;
}

::view-transition-group(active-product-image) {
  animation-duration: 340ms;
  animation-timing-function: var(--ease-apple-out);
}

@media (prefers-reduced-motion: reduce) {
  ::view-transition-group(*),
  ::view-transition-old(*),
  ::view-transition-new(*) {
    animation-duration: 120ms !important;
  }
}
```

- Never assign duplicate `view-transition-name` values on the same page.
- Never trigger view transitions on filter toggles, sorting, or rapid pagination (`router.refresh()`).

---

## 6. Multimodal Feedback & Haptic Mapping

From Apple's *Designing Audio-Haptic Experiences* — follow **Causality** (fire on the exact causal moment), **Harmony** (same frame as visual state), and **Utility** (reserve for meaningful commits):

| UI Event | SwiftUI `.sensoryFeedback` | UIKit Equivalent | Web Visual / Tactile Cue |
| --- | --- | --- | --- |
| Segmented tab / picker tick | `.selection` | `UISelectionFeedbackGenerator` | `320ms` sliding pill + `scale(0.97)` |
| Primary button commit / toggle flip | `.impact(weight: .light)` | `UIImpactFeedbackGenerator(.light)` | `scale(0.96)` on pointer-down (`150ms`) |
| Sheet snap / boundary detent | `.impact(weight: .medium, intensity: 0.7)` | `UIImpactFeedbackGenerator(.medium)` | Critically damped spring settle |
| Server-confirmed order / save | `.success` | `UINotificationFeedbackGenerator(.success)` | Crossfade checkmark + subtle status pill |
| Validation / destructive warning | `.warning` | `UINotificationFeedbackGenerator(.warning)` | Inline message + focus first invalid field |
| Failed request / rejected input | `.error` | `UINotificationFeedbackGenerator(.error)` | `aria-live="polite"` error + crisp border shift |

Never trigger `.success` haptics optimistically before a network commit actually succeeds.

---

## 7. Signature Micro-Interaction & Performance Rules

- **Press scale:** `scale(0.96)` (range `0.96–0.97`, never `< 0.95`) over `150ms` ease-out; offer a `static` escape hatch.
- **Never animate from `scale(0)`:** Enter dialogs/menus/cards from `scale(0.95)` + `opacity: 0`.
- **Origin-aware popovers:** Scale dropdowns/tooltips from their trigger via `transform-origin` (modals stay centered).
- **Contextual icon cross-fade:** `scale: 0.25 → 1`, `opacity: 0 → 1`, `filter: blur(4px) → blur(0px)`, spring `0.3s / bounce: 0` inside `<AnimatePresence initial={false} mode="popLayout">` (CSS fallback: both icons mounted, `300ms cubic-bezier(0.2, 0, 0, 1)`).
- **Blur to mask awkward crossfades:** Subtle `filter: blur(2px)` (never `> 20px`) blends rapid state swaps into one continuous morph.
- **Instant subsequent tooltips:** Delay first hover, then `transition-duration: 0ms` (`[data-instant]`) across adjacent toolbar items.
- **Asymmetric hold-to-confirm:** `1.5–2s linear` `clip-path: inset(0 100% 0 0)` → `inset(0 0 0 0)` on press; `200ms var(--ease-apple-out)` snap-back on release.
- **Compositor-only & zero `transition: all`:** Animate `transform`, `opacity`, `clip-path`, and light `filter`. Never animate parent CSS variables during drag (`el.style.transform` directly). Wrap Motion apps in `<LazyMotion features={loadFeatures} strict>`.
- **Reduced motion:** Replace travel/springs/parallax with `150–200ms` opacity fades or instant switches; stop all loops.

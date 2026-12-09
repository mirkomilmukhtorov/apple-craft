/**
 * apple-craft starter motion module (drop-in TypeScript, framework-agnostic)
 * Verified apple.com easing curves, WWDC critically damped springs, and
 * Designing Fluid Interfaces (WWDC 2018) momentum & rubber-banding math.
 */

/** Verified live apple.com cubic-bezier curves (2026) as [x1, y1, x2, y2] tuples. */
export const APPLE_CURVES = {
  curtain: [0.4, 0, 0.6, 1] as const,
  decel: [0, 0, 0.5, 1] as const,
  classic: [0.28, 0.11, 0.32, 1] as const,
  swift: [0, 0, 0.2, 1] as const,
  out: [0.33, 1, 0.68, 1] as const,
  drawer: [0.32, 0.72, 0, 1] as const,
  outStrong: [0.23, 1, 0.32, 1] as const,
  inOutStrong: [0.77, 0, 0.175, 1] as const,
} as const;

export const MOTION_EASE = APPLE_CURVES.out;

/** Verified apple.com `.tabnav` 320ms sliding pill indicator transition. */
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

export const REVEAL_METRICS = {
  duration: 0.44,
  baseDelay: 0.03,
  staggerDelay: 0.06,
  desktopTravelY: 12,
  phoneTravelY: 7,
  mediaInitialScale: 0.985,
  threshold: 0.15,
} as const;

/**
 * WWDC critically damped spring presets (`bounce: 0` by default).
 * Compatible with `motion/react` and `framer-motion`.
 * Reserve `momentum` strictly for gestures that carried physical velocity.
 */
export const MOTION_SPRINGS = {
  tactile: { type: 'spring' as const, duration: 0.22, bounce: 0 },
  snappy: { type: 'spring' as const, duration: 0.28, bounce: 0 },
  digit: { type: 'spring' as const, duration: 0.28, bounce: 0 },
  iconSwap: { type: 'spring' as const, duration: 0.30, bounce: 0 },
  panel: { type: 'spring' as const, duration: 0.34, bounce: 0 },
  track: { type: 'spring' as const, duration: 0.40, bounce: 0 },
  momentum: { type: 'spring' as const, duration: 0.40, bounce: 0.2 },
} as const;

export const REDUCED_INSTANT = { duration: 0 } as const;

/**
 * Apple WWDC Designing Fluid Interfaces momentum projection formula.
 * Projects resting travel distance from release velocity (px/s).
 * @param initialVelocityPxPerSec Release velocity in px/s.
 * @param decelerationRate 0.998 for normal scroll feel; 0.99 for snappier sheets.
 */
export function projectMomentum(
  initialVelocityPxPerSec: number,
  decelerationRate = 0.998,
): number {
  return ((initialVelocityPxPerSec / 1000) * decelerationRate) / (1 - decelerationRate);
}

/**
 * Progressive rubber-band damping past a natural boundary.
 * @param overshoot Distance dragged beyond the boundary (px, signed).
 * @param dimension Axis size of the container or viewport (px, > 0).
 * @param constant Resistance factor (Apple default ~0.55; tighter sheet ~0.35).
 */
export function rubberband(
  overshoot: number,
  dimension: number,
  constant = 0.55,
): number {
  const safeDim = Math.max(1, dimension);
  return (overshoot * safeDim * constant) / (safeDim + constant * Math.abs(overshoot));
}

/**
 * Decides whether a drag release should commit dismissal using both projected
 * distance and quick-flick velocity (> 110 px/s).
 */
export function shouldDismissGesture(
  offsetPx: number,
  velocityPxPerSec: number,
  containerSizePx: number,
  thresholdRatio = 0.38,
): boolean {
  const projected = offsetPx + projectMomentum(velocityPxPerSec, 0.99);
  return projected > containerSizePx * thresholdRatio || velocityPxPerSec > 110;
}

/** Safe browser reduced-motion query helper (returns false during SSR). */
export function prefersReducedMotion(): boolean {
  if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') {
    return false;
  }
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

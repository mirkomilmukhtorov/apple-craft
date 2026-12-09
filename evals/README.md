# apple-craft Reproducible Benchmark

Objective comparison of paired **Baseline (generic AI template)** vs. **`apple-craft`** implementations across three common UI surfaces, measured by both static linting (`scripts/apple_lint.py`) and live headless-Chrome rendered DOM inspection (`scripts/apple_audit.mjs` at `1440×900` desktop, `390×844` touch mobile, and `prefers-reduced-motion: reduce`).

## Measured Results (`evals/results.json`)

| Benchmark | Baseline Score | Baseline Issues (Lint + Live DOM) | `apple-craft` Score | `apple-craft` Issues (Lint + Live DOM) |
| --- | :---: | :---: | :---: | :---: |
| SaaS Landing Hero & Feature Strip | **0/100** | `4` + `19` | **100/100** | `0` + `0` |
| Account Settings & Preferences | **0/100** | `3` + `14` | **100/100** | `0` + `0` |
| Product Detail (Swatches & Stepper) | **0/100** | `3` + `20` | **100/100** | `0` + `0` |

### What Baseline Fixtures Triggered
- **Computed WCAG Contrast Failures:** low-contrast `#38bdf8`, `#22c55e`, `#fb923c` primary buttons with white text and `#9ca3af` muted text failing `4.5:1`.
- **Undersized Mobile Hit Targets:** `20×20px` swatch dots, `24×24px` stepper buttons, and `26–32px` CTA buttons failing Apple HIG `44×44px` minimum.
- **Concentric Corner Violations:** equal `12px` nested radii inside `12px` padding (`outer != inner + padding`).
- **Accessibility & Motion Regressions:** `<div onClick>`, `outline: none` without `:focus-visible`, `transition: all`, sluggish `ease-in`, missing `prefers-reduced-motion`, and unsmoothed macOS root text.

## Reproduce Locally

```bash
node evals/run_eval.mjs
```

Requires Node 18+, Python 3, and local Chrome/Chromium (zero npm or pip packages).

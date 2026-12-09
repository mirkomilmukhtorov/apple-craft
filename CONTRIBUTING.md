# Contributing to apple-craft

Contributions that improve Apple-grade visual craft, motion accuracy, accessibility verification, or cross-platform developer experience are welcome.

## Design Principles for PRs

1. **Brand-agnostic:** Keep all defaults neutral and portable. Never tie templates, examples, or rules to a private product or opinionated palette.
2. **Zero external dependencies:** `scripts/*.py` must remain Python 3 stdlib-only, and `bin/cli.mjs` must remain Node 18+ stdlib-only.
3. **Progressive disclosure:** Keep `SKILL.md` concise so agent context stays lean; place detailed recipes and code in `references/` or `templates/`.
4. **Verify every change:** Every starter template and demo file must pass our own linters (`apple_lint.py` and `swiftui_lint.py`) with zero findings.

## Local Verification Checklist

Before opening a pull request, run:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/apple_lint.py templates/ demo/ --fail-on low
python3 scripts/swiftui_lint.py templates/ --fail-on low
node bin/cli.mjs --help
```

## High-Value Ideas for Contributors

- Framework starter adapters (Vue 3, Svelte 5, Astro, React Native / Expo).
- Additional SwiftUI HIG rules in `scripts/swiftui_lint.py` (e.g., stacked `.glassEffect` detection, missing `ContentUnavailableView` hints).
- macOS window/toolbar starter template (`templates/AppleMacScene.swift`).
- Automated contrast tests against additional WCAG 2.2 dark-mode surfaces.

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- Single-file landing page template: semantic HTML, dark mode, design tokens
  at the top of the file, no build step, no framework.
- DraftByte Design System v2 re-theme ("Refined Brutalism"): brand font trio
  (Archivo Black / Space Grotesk / Space Mono) loaded via Google Fonts with
  system fallbacks, fluid Major-Third clamp() type scale, polish layer
  (`::selection`, 3px `:focus-visible` ring, styled scrollbars,
  tabular-nums on prices), hard offset shadows and square structural radii.
- Header light/dark toggle with `localStorage` persistence; `data-theme` is
  set by an inline bootstrap script before first paint (no FOUC).
- Theme-combo test suite: all 3 accents × 2 modes = 6 valid combinations
  must pass the WCAG AA contrast checker, and override sheets may only
  remap accent tokens (structure tokens are locked to the default sheet).

### Changed

- Re-themed to Design System v2 ("Refined Brutalism"): paper `#faf6ed` /
  ink `#191713` palette, ink borders, hard 4px-offset shadows, square
  structural radii, fluid clamp() type scale.
- Themes are accent-remap sheets only: `default` (violet), `tangerine`,
  `pink` — replacing `forest` and `ink-blue`. All 6 combos AA-verified at
  build time (extended pairs incl. label-on-accent-fill and accent/surface).
- `tools/build.py` contrast checker now covers 7 required pairs (light +
  dark), including `accent-text/accent-fill`.
- Fonts: system-ui stack replaced by the DraftByte trio (Archivo Black /
  Space Grotesk / Space Mono); caps labels use positive tracking; prices
  use Space Mono with tabular-nums.

- THEMING.md: guide to restyling via CSS custom properties.
- README with usage instructions and MIT license.

### Changed

- **Restructured into a multi-file repository** (no functional change to the
  page): markup lives in `src/index.template.html`, styles in
  `src/css/main.css`, scripts in `src/js/main.js`. The root `index.html` is
  replaced by the build output `dist/index.html`.
- Theming formalized: `themes/*.css` are pure token-override sheets
  (`default`, `ink-blue`, `forest`); `tools/build.py --theme` bakes any theme
  into the single-file output. Hand-editing tokens still works.
- Added `tools/build.py` (stdlib-only): assembles `dist/index.html`, validates
  internal anchors, WCAG AA contrast (light + dark) and HTML structure; exits
  non-zero on failure.
- Added `tests/test_build.py` (stdlib unittest, 19 tests).
- Added GitHub Actions CI (`.github/workflows/ci.yml`): tests, builds for all
  shipped themes, HTML structure validation.
- README now documents what/why/structure/build/theming/limitations. The
  "WCAG 2.1 AA" claim is now backed by automated contrast + semantic HTML
  checks (and caveats are stated explicitly).

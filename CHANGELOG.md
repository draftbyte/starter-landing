# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- Single-file landing page template: semantic HTML, dark mode, design tokens
  at the top of the file, no build step, no framework.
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

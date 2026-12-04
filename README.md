# Starter Landing

A polished, production-ready **single-file HTML landing page** by [DraftByte](https://github.com/draftbyte). One file, zero dependencies — copy `index.html` anywhere and it works.

## What

A landing-page template: hero, social-proof strip, feature grid, pricing tiers, FAQ, contact CTA — with dark mode, responsive layout, and an accessible, progressive-enhancement implementation.

## Why

The product's selling point is **build-less for users**: the distributable is one `index.html` with all CSS and JS inlined, no frameworks, no npm. The brand font trio loads from Google Fonts (the only external reference, with full system fallbacks). The *repo*, however, is a serious multi-file project — source files, a build tool, tests and CI — so the template is testable and its claims are verified rather than asserted.

## Repository structure

```
starter-landing/
├── dist/                       # built output (generated, not committed)
│   └── index.html              # ← the single-file distributable
├── src/
│   ├── index.template.html     # semantic markup + {{CSS}} / {{JS}} placeholders
│   ├── css/main.css            # reset, layout, components (tokens via var())
│   └── js/main.js              # mobile nav toggle + scroll reveal (progressive enhancement)
├── themes/
│   ├── default.css             # full v2 token sheet: shared structure + violet accent (light + dark)
│   ├── tangerine.css           # accent-remap override themes
│   └── pink.css
├── tools/
│   └── build.py                # stdlib-only inliner + validation (anchors, contrast, HTML)
├── tests/
│   └── test_build.py           # stdlib unittest suite
├── .github/workflows/ci.yml    # tests + build + HTML structure validation
├── README.md / THEMING.md / CHANGELOG.md / LICENSE / .gitignore
```

## Build

Python 3 stdlib only — no npm, no third-party packages.

```bash
python3 tools/build.py                              # default theme → dist/index.html
python3 tools/build.py --theme themes/tangerine.css    # bake a theme
python3 tools/build.py --out my-landing.html        # custom output path
python3 -m unittest discover -s tests               # run the test suite
```

The build validates its own output and **fails (exit 1)** on:

- broken internal anchors (`href="#x"` with no `id="x"`)
- WCAG AA contrast failures (4.5:1) on required color pairs, in **both** light and dark mode
- HTML structure errors (unbalanced tags, missing/extra `<h1>`, `<img>` without `alt`)

Missing theme file exits 2.

## Theming

Every color, font and spacing unit is a CSS custom property. `themes/*.css` are pure **accent-remap sheets** over the shared Design System v2 token sheet (violet / tangerine / pink — structure is never remapped, and the test suite enforces this); `--theme` bakes any theme into the single-file output. Users who skip the build can still hand-edit the token block at the top of `dist/index.html` — the UX from v0.1 is preserved. Full guide: [THEMING.md](THEMING.md).

## Accessibility

The template **targets WCAG 2.1 AA** and the repo backs that claim with automated checks instead of asserting it blind:

- **Contrast** — every shipped theme is checked at build time and in CI: text, muted text, accent-on-background, and text-on-accent pairs must reach 4.5:1 in light *and* dark mode (see `tools/build.py::check_contrast`).
- **Semantic HTML** — CI asserts balanced tags, exactly one `<h1>`, and alt text on all images (stdlib `html.parser`-based checker).
- **By construction** — semantic landmarks (`header`/`main`/`footer`/`nav`), skip link, visible focus states, `aria-expanded` on the nav toggle, Escape-to-close mobile nav, 44px tap targets, `prefers-reduced-motion` support, works with JavaScript disabled.

Not covered automatically (manual review): screen-reader announcement quality, keyboard traps in dynamic widgets, full WCAG success-criterion audit.

## Getting the file

- **Build it yourself**: `python3 tools/build.py` and take `dist/index.html`.
- **CI artifacts**: every CI run uploads the built themes as artifacts.

Deploy: copy `index.html` to any static host (GitHub Pages, Netlify, Cloudflare Pages, S3, nginx, …). That's it.

## Limitations

- FAQ and mobile nav are the only interactive elements; there is no carousel, no form handling, no backend.
- Social-proof logos and pricing tiers are clearly-marked placeholders — edit them.
- Brand fonts (Archivo Black / Space Grotesk / Space Mono) load from Google Fonts with system fallbacks declared in the tokens — the page renders fine offline or if the CDN is blocked, just in the fallback type.
- `build.py` is a preprocessor inliner, not a minifier — output stays readable on purpose.
- The automated a11y checks cover contrast and structure, not the full WCAG audit.

## License

[MIT](LICENSE) — Copyright (c) 2026 DraftByte. Use it for personal or commercial projects, no attribution required.

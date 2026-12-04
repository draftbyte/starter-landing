# Theming Guide

All colors, fonts and spacing in the template are CSS custom properties (design tokens). Themes are **pure accent-remap sheets**: they change the signature accent tokens only — never the shared structure (paper/ink palette, brand type trio, 4px spacing scale, hard shadows). This is the DraftByte Design System v2 model: ink carries the structure, the accent carries the meaning.

## How the system works

```
themes/default.css   full v2 token sheet (shared structure + violet accent, light + dark)
themes/<name>.css    accent-remap override (accent tokens only, light + dark)
src/css/main.css     all component/layout CSS, uses var(--token) only
```

`tools/build.py` assembles the single-file output as:

```
themes/default.css  →  [your theme override]  →  src/css/main.css
```

Build any theme:

```bash
python tools/build.py                                    # default (violet)
python tools/build.py --theme themes/tangerine.css       # tangerine accent
python tools/build.py --theme themes/pink.css --out dist/index.html
```

Every build runs the contrast checker (`AA ≥ 4.5:1` on all required color pairs — text, muted, accent-as-text, and label-on-accent-fill — in **both** light and dark mode) and the HTML structure check (balanced tags, single `<h1>`, alt on every image). A theme that breaks contrast fails the build with exit code 1. The test suite additionally asserts that all 3 accents × 2 modes = **6 valid combinations** pass, and that override sheets never redefine structure tokens.

## Dark mode

Dark mode is a designed palette ("Ink Night"), not an inversion. The inline head script sets `data-theme` on `<html>` **before first paint** (stored override in `localStorage` wins, otherwise `prefers-color-scheme`), so a hard reload in dark shows no white flash. The header toggle button flips the theme and persists the choice. Without JavaScript the page renders in light mode.

## Shipped themes

| Theme | File | Accent text on paper (light / dark) | Fill (light / dark) |
|---|---|---|---|
| Default (violet) | `themes/default.css` | `#5a3de0` / `#a08bff` | `#6c4df6` / `#a08bff` |
| Tangerine | `themes/tangerine.css` | `#a84e00` / `#ff9d5c` | `#ff8a3d` / `#ff9d5c` |
| Pink | `themes/pink.css` | `#b01e56` / `#ff8fb0` | `#ff6b9a` / `#ff8fb0` |

Accent usage rules: links/borders/focus use the text-grade `--color-accent`; fills (primary CTA, feature icons) use `--color-accent-fill` with `--color-accent-text` as the label. Every pair is AA-verified at build time; body pairs are AAA (≥ 7:1).

## Typography

The brand trio is loaded once via Google Fonts (same approach as draftby-website) with system fallbacks declared in the tokens, so the page works offline or when the CDN is blocked:

| Token | Family | Use |
|---|---|---|
| `--font-display` | Archivo Black | hero display only |
| `--font-sans` | Space Grotesk | headings, UI, body (never below 400) |
| `--font-mono` | Space Mono | brand mark, labels, prices (tabular-nums) |

Font sizes are a fluid Major-Third `clamp()` scale (`--text-xs` … `--text-hero`), so all type honors user zoom.

## Writing your own theme

Create a file with **only** accent token overrides — in both light and dark mode. Do not redefine structure tokens (the build/test suite rejects that):

```css
:root {
  --color-accent: #0f766e;        /* text-grade on paper — verify ≥ 4.5:1 */
  --color-accent-strong: #0c5d57;
  --color-accent-fill: #14b8a6;   /* fill + label must reach 4.5:1 */
  --color-accent-fill-strong: #0d9488;
  --color-accent-text: #191713;
}
[data-theme="dark"] {
  --color-accent: #5eead4;
  --color-accent-strong: #8ef0dd;
  --color-accent-fill: #5eead4;
  --color-accent-fill-strong: #8ef0dd;
  --color-accent-text: #141310;
}
```

Then run `python tools/build.py --theme themes/your-theme.css` — the contrast checker will fail the build if any pair misses AA. Alternatively hand-edit the token block at the top of `dist/index.html` and keep the same rules.

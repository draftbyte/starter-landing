# Theming Guide

All colors, fonts and spacing in the template are CSS custom properties (design tokens). Themes are **pure token-override sheets** — no selectors, no layout rules — so swapping a theme never touches markup or component CSS.

## How the system works

```
themes/default.css   base token sheet (light palette + dark-mode overrides)
themes/<name>.css    optional override sheet (only the tokens you want to change)
src/css/main.css     all component/layout CSS, uses var(--token) only
```

`tools/build.py` assembles the single-file output as:

```
themes/default.css  →  [your theme override]  →  src/css/main.css
```

Because overrides come **after** the base tokens, later declarations win. Build any theme:

```bash
python tools/build.py                                # default palette
python tools/build.py --theme themes/forest.css      # forest palette
python tools/build.py --theme themes/ink-blue.css --out dist/index.html
```

Every build runs the contrast checker (`AA ≥ 4.5:1` on all required color pairs, light **and** dark mode) and the HTML structure check (balanced tags, single `<h1>`, alt on every image). A theme that breaks contrast fails the build with exit code 1 — this is how the "WCAG 2.1 AA" claim in the README is verified, not just asserted.

## Shipped themes

| Theme | File | Accent (light / dark) |
|---|---|---|
| Default (warm paper / violet) | `themes/default.css` | `#7c3aed` / `#a78bfa` |
| Ink-blue | `themes/ink-blue.css` | `#1d4ed8` / `#93c5fd` |
| Forest | `themes/forest.css` | `#15803d` / `#4ade80` |

## Writing your own theme

Create a file with **only** token overrides — override colors in both light and dark mode:

```css
/* themes/brand.css */
:root {
  --color-accent: #b45309;
  --color-accent-strong: #92400e;
  --color-accent-text: #ffffff;
}

@media (prefers-color-scheme: dark) {
  :root {
    --color-accent: #fbbf24;
    --color-accent-strong: #fcd34d;
    --color-accent-text: #451a03;
  }
}
```

Then: `python tools/build.py --theme themes/brand.css`

Contrast requirements (enforced automatically):

- `--color-accent` vs `--color-bg` ≥ 4.5:1 — links, focus ring
- `--color-accent-text` vs `--color-accent` ≥ 4.5:1 — button labels, icons
- `--color-text` / `--color-text-muted` vs `--color-bg` ≥ 4.5:1

## Changing fonts

Override the two font tokens in a theme file (or edit them in `themes/default.css`):

```css
:root {
  --font-sans: "Source Serif 4", Georgia, serif;
  --font-mono: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
}
```

Keep a fallback in the stack. The default system stack loads with zero network requests.

## Changing spacing & layout

Spacing uses a strict 4px scale (`--space-1` … `--space-9`). Override any of these in a theme file too — `--max-width`, `--radius`, `--header-height` work the same way.

## Removing sections

Each section is a self-contained `<section>` block in `src/index.template.html` (marked by comment banners). To remove one, delete its block **and** its `<li>` from the header nav and footer nav — otherwise an internal anchor points at a missing `id` and the build's anchor check fails. That failure is intentional: it catches broken navigation before you ship.

# Theming Guide

Everything visual in `index.html` is driven by CSS custom properties declared in the `:root` block at the top of the file. No build step — edit and save.

## Change the accent color

Edit three tokens (and their dark-mode twins in the `@media (prefers-color-scheme: dark)` block just below):

```css
--color-accent: #7c3aed;        /* links, buttons, focus ring */
--color-accent-strong: #6d28d9; /* hover state */
--color-accent-text: #ffffff;   /* text/icons on accent */
```

Example — ink-blue accent:

```css
--color-accent: #1d4ed8;
--color-accent-strong: #1e40af;
--color-accent-text: #ffffff;
```

Dark mode equivalents:

```css
--color-accent: #93c5fd;
--color-accent-strong: #bfdbfe;
--color-accent-text: #1c1917;
```

**Accessibility check:** whatever accent you pick, keep the contrast of `--color-accent` against `--color-bg` ≥ 4.5:1 (links and focus ring), and `--color-accent-text` against `--color-accent` ≥ 4.5:1 (button labels). Verify with any contrast checker.

## Swap the fonts

Fonts are two tokens:

```css
--font-sans: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
--font-mono: ui-monospace, "SF Mono", "Cascadia Code", Menlo, Consolas, monospace;
```

To use a webfont, add a `<link>` in `<head>` (e.g. Google Fonts or self-hosted `@font-face`) and set:

```css
--font-sans: "Source Serif 4", Georgia, serif;
```

Keep a fallback in the stack so the page still renders if the font fails to load. The default system stack loads with zero network requests — swap only if brand needs it.

## Turn sections on/off

Each section is a self-contained `<section>` block in `<main>`. To remove one, delete its whole block (the comment banners mark where each starts/ends):

| Section | Markup to remove | Notes |
|---|---|---|
| Social proof | `<section class="social-proof">…</section>` | Placeholder; safe to delete entirely |
| Pricing | `<section id="pricing">…</section>` | Also remove its links in header nav and footer |
| FAQ | `<section id="faq">…</section>` | `<details>`-based; no JS involved |
| Features | `<section id="features">…</section>` | Cards are independent `<article>`s — trim to 3 by deleting cards |

If you remove a section, also delete its `<li>` from the header `<nav>` and footer nav so no anchor points at a missing `id`.

To remove the scroll-reveal effect, delete the `<script>` block and the `html.js-enabled .reveal` CSS rules — sections render fully visible without them.

## Adjust spacing & layout

- Spacing uses a strict 4px scale: `--space-1` (4px) through `--space-9` (96px). Change the scale values once and the whole page reflows consistently.
- `--max-width` (default `1080px`) controls the content container.
- Feature grid breakpoints live in the `@media` rules under `FEATURES` / `PRICING` (3 → 2 → 1 columns at 900px / 560px).

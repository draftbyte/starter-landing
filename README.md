# Starter Landing

A polished, production-ready **single-file HTML landing page** by [DraftByte](https://github.com/draftbyte). One file, zero dependencies, no build step — copy it anywhere and it works.

## Features

- **Single file** — all CSS and JS inline in `index.html`. No frameworks, no package manager, no build.
- **Zero dependencies** — system font stack, inline SVG icons, no external requests.
- **No tracking** — no analytics, no cookies, no third-party scripts.
- **Accessible (WCAG 2.1 AA)** — semantic landmarks, skip link, visible focus states, 44px tap targets, labeled nav, reduced-motion support.
- **Dark mode** — automatic via `prefers-color-scheme`; both palettes live in one token block.
- **Responsive** — CSS Grid + custom properties; mobile nav with accessible toggle (`aria-expanded`, Escape to close).
- **Progressive enhancement** — works with JavaScript disabled; JS only powers the mobile nav toggle and scroll reveal.
- **Theming** — every color, font, and spacing unit is a CSS custom property declared at the top of the file.

## Sections

1. Sticky header with anchor nav
2. Hero (headline + sub + 2 CTAs)
3. Social proof strip (clearly-marked placeholder)
4. Features (6-card grid, inline SVG icons)
5. Pricing (3 tiers, clearly-marked placeholder)
6. FAQ (`<details>`/`<summary>`, no JS)
7. Contact CTA + footer

## Deploy

It's one static file — deployment is just copying it.

**GitHub Pages**

```bash
# In your repo, or fork this one:
git add index.html && git commit -m "Add landing page" && git push
# Repo Settings → Pages → Source: deploy from branch (main, /root or /docs)
```

**Netlify**

- Drag and drop the folder onto [app.netlify.com/drop](https://app.netlify.com/drop), or
- `netlify deploy --dir .` with the Netlify CLI.

**Any static host** (Cloudflare Pages, Vercel, S3, nginx, …): copy `index.html` into your web root. Done.

## Customize

All design decisions are CSS custom properties in one `:root` block at the top of `index.html`:

| Token | Default | Controls |
|---|---|---|
| `--color-bg` | `#fdfcfa` | Page background |
| `--color-surface` | `#ffffff` | Cards, raised surfaces |
| `--color-text` | `#1c1917` | Primary text |
| `--color-text-muted` | `#57534e` | Secondary text |
| `--color-accent` | `#7c3aed` | Links, primary buttons, focus ring |
| `--color-accent-strong` | `#6d28d9` | Accent hover state |
| `--color-accent-text` | `#ffffff` | Text on accent backgrounds |
| `--color-border` | `#e7e5e4` | Hairlines, card borders |
| `--font-sans` | system stack | Body & headings |
| `--font-mono` | system mono | Placeholder logos |
| `--text-*` | rem scale | Type sizes (hero uses `clamp()`) |
| `--space-*` | 4px scale | All spacing (`--space-1` … `--space-9`) |
| `--max-width` | `1080px` | Content container width |
| `--radius`, `--radius-sm` | `8px` / `4px` | Corner rounding |
| `--header-height` | `64px` | Sticky header height |

Dark-mode values override the same tokens in a `@media (prefers-color-scheme: dark)` block directly below — edit both when changing colors. See [THEMING.md](THEMING.md) for recipes (accent swap, custom fonts, removing sections).

## License

[MIT](LICENSE) — Copyright (c) 2026 DraftByte. Use it for personal or commercial projects, no attribution required.

#!/usr/bin/env python3
"""Build tool for the DraftByte starter landing template.

Assembles the multi-file source (template + CSS + JS + theme) into a
single-file, zero-dependency ``dist/index.html`` — the artifact users
copy to any static host.

Python stdlib only; no third-party dependencies (org rule: $0 / stdlib-first).

Usage:
    python3 tools/build.py                        # default theme, writes dist/index.html
    python3 tools/build.py --theme themes/forest.css
    python3 tools/build.py --out dist/index.html --theme themes/ink-blue.css

Exit codes:
    0  success
    1  build failure (missing file, bad placeholder, anchor broken,
       failed contrast or HTML checks)
    2  usage error
"""

from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TEMPLATE = REPO / "src" / "index.template.html"
MAIN_CSS = REPO / "src" / "css" / "main.css"
MAIN_JS = REPO / "src" / "js" / "main.js"
BASE_TOKENS = REPO / "themes" / "default.css"

PLACEHOLDER_CSS = "{{CSS}}"
PLACEHOLDER_JS = "{{JS}}"

# Required color pairs for WCAG 2.1 AA (4.5:1 for normal text).
# Every pair must hold in BOTH light and dark mode.
AA_MIN_RATIO = 4.5


# ---------------------------------------------------------------------------
# Color / contrast utilities
# ---------------------------------------------------------------------------

def parse_color(value: str):
    """Parse a #rgb / #rrggbb / rgb(...) / rgba(...) color to (r, g, b)."""
    value = value.strip()
    m = re.fullmatch(r"#([0-9a-fA-F]{3})\b", value)
    if m:
        r, g, b = m.group(1)
        return (int(r * 2, 16), int(g * 2, 16), int(b * 2, 16))
    m = re.fullmatch(r"#([0-9a-fA-F]{6})", value)
    if m:
        h = m.group(1)
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    m = re.fullmatch(r"rgba?\(([^)]+)\)", value)
    if m:
        parts = [p.strip() for p in m.group(1).split(",")]
        nums = [float(p[:-1]) if p.endswith("%") else float(p) for p in parts[:3]]
        if parts[3:] and float(parts[3]) == 0:
            return None  # fully transparent — skip
        rgb = tuple(int(round(v * 2.55)) if p.endswith("%") else int(v)
                    for v, p in zip(nums, parts[:3]))
        return rgb
    return None


def _srgb_channel_to_linear(c: float) -> float:
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb) -> float:
    r, g, b = (_srgb_channel_to_linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg, bg) -> float:
    l1 = relative_luminance(fg)
    l2 = relative_luminance(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def parse_tokens(css_text: str) -> dict:
    """Extract CSS custom-property declarations as {name: value}.

    Returns all declarations found, including inside @media blocks (dark-mode
    overrides shadow the base values in source order).
    """
    tokens = {}
    for name, value in re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", css_text):
        tokens[name] = value.strip()
    return tokens


def extract_color_tokens(css_text: str) -> dict:
    """Return only tokens whose value is a parseable color."""
    tokens = {}
    for name, value in parse_tokens(css_text).items():
        if name.startswith("--color") and parse_color(value) is not None:
            tokens[name] = parse_color(value)
    return tokens


def check_contrast(css_text: str) -> list:
    """Validate required WCAG AA color pairs in the assembled CSS.

    Returns a list of (pair_name, ratio) failures; empty list = pass.
    The token sheet contains both light values and dark-mode overrides;
    the same rules must hold for both, so we evaluate the *base* set
    (first declarations) and the *final* set (overrides applied) —
    together they cover light + dark palettes.
    """
    failures = []
    all_decls = re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", css_text)
    base, final = {}, {}
    for name, value in all_decls:
        if not name.startswith("--color"):
            continue
        rgb = parse_color(value)
        if rgb is None:
            continue
        final[name] = rgb
        base.setdefault(name, rgb)

    pairs = [
        ("text/bg", "--color-text", "--color-bg"),
        ("muted/bg", "--color-text-muted", "--color-bg"),
        ("accent/bg", "--color-accent", "--color-bg"),
        ("accent/surface", "--color-accent", "--color-surface"),
        ("text/surface", "--color-text", "--color-surface"),
        ("accent-text/accent-fill", "--color-accent-text", "--color-accent-fill"),
        ("accent-text/accent", "--color-accent-text", "--color-accent"),
    ]
    for mode, tokens in (("light", base), ("dark", final)):
        for label, fg_key, bg_key in pairs:
            fg, bg = tokens.get(fg_key), tokens.get(bg_key)
            if fg is None or bg is None:
                failures.append((f"{mode}:{label}", None))
                continue
            # The ratio rule is direction-agnostic, so the same pair check
            # covers light and dark (accent-text sits on accent in both).
            ratio = contrast_ratio(fg, bg)
            if ratio < AA_MIN_RATIO:
                failures.append((f"{mode}:{label}", round(ratio, 2)))
    return failures


# ---------------------------------------------------------------------------
# HTML structure validation (stdlib html.parser)
# ---------------------------------------------------------------------------

VOID_ELEMENTS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}


class StructureChecker(HTMLParser):
    """Checks balanced tags, exactly one <h1>, and alt text on every <img>."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []
        self.h1_count = 0
        self.imgs_without_alt = 0

    def handle_starttag(self, tag, attrs):
        if tag == "h1":
            self.h1_count += 1
        if tag == "img":
            if not any(k == "alt" for k, _ in attrs):
                self.imgs_without_alt += 1
        if tag not in VOID_ELEMENTS:
            self.stack.append((tag, self.getpos()))

    def handle_endtag(self, tag):
        if tag in VOID_ELEMENTS:
            return
        if not self.stack:
            self.errors.append(f"line {self.getpos()[0]}: closing </{tag}> with no open tag")
            return
        open_tag, pos = self.stack.pop()
        if open_tag != tag:
            self.errors.append(
                f"line {self.getpos()[0]}: </{tag}> does not match <{open_tag}> opened at line {pos[0]}"
            )

    def finish(self):
        for open_tag, pos in self.stack:
            self.errors.append(f"line {pos[0]}: <{open_tag}> never closed")
        if self.h1_count != 1:
            self.errors.append(f"expected exactly 1 <h1>, found {self.h1_count}")
        if self.imgs_without_alt:
            self.errors.append(f"{self.imgs_without_alt} <img> element(s) missing alt")
        return self.errors


def validate_html(html_text: str) -> list:
    checker = StructureChecker()
    checker.feed(html_text)
    checker.close()
    return checker.finish()


# ---------------------------------------------------------------------------
# Anchor validation
# ---------------------------------------------------------------------------

def collect_anchors(html_text: str):
    """Return (ids_defined, hrefs_fragment) from the built page."""
    ids_defined = set(re.findall(r'id="([^"]+)"', html_text))
    hrefs = re.findall(r'href="#([^"]+)"', html_text)
    return ids_defined, hrefs


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

def build(theme_path: Path | None = None, out_path: Path | None = None,
          check: bool = True) -> str:
    """Assemble the single-file output. Raises SystemExit(1) on any failure."""
    for path in (TEMPLATE, MAIN_CSS, MAIN_JS, BASE_TOKENS):
        if not path.is_file():
            print(f"build: missing required file: {path.relative_to(REPO)}", file=sys.stderr)
            raise SystemExit(1)

    template = TEMPLATE.read_text(encoding="utf-8")
    css = BASE_TOKENS.read_text(encoding="utf-8")

    if theme_path is not None:
        if not theme_path.is_file():
            print(f"build: theme file not found: {theme_path}", file=sys.stderr)
            raise SystemExit(2)
        css += "\n\n" + theme_path.read_text(encoding="utf-8")

    css += "\n\n" + MAIN_CSS.read_text(encoding="utf-8")
    js = MAIN_JS.read_text(encoding="utf-8")

    for placeholder, replacement in ((PLACEHOLDER_CSS, css), (PLACEHOLDER_JS, js)):
        if replacement.count(PLACEHOLDER_CSS) or replacement.count(PLACEHOLDER_JS):
            print("build: CSS/JS source must not contain template placeholders", file=sys.stderr)
            raise SystemExit(1)
        if placeholder not in template:
            print(f"build: template is missing the {placeholder} placeholder", file=sys.stderr)
            raise SystemExit(1)
        template = template.replace(placeholder, replacement)

    if PLACEHOLDER_CSS in template or PLACEHOLDER_JS in template:
        print("build: unreplaced placeholder remains in output", file=sys.stderr)
        raise SystemExit(1)

    if check:
        # Anchor cross-check: every internal link must point at a defined id.
        ids_defined, hrefs = collect_anchors(template)
        broken = sorted({h for h in hrefs if h not in ids_defined})
        if broken:
            print("build: broken internal anchors: " + ", ".join(f"#{b}" for b in broken),
                  file=sys.stderr)
            raise SystemExit(1)

        # Contrast check on the assembled token sheet (light + dark).
        failures = check_contrast(css)
        if failures:
            for pair, ratio in failures:
                if ratio is None:
                    print(f"build: contrast check: missing token for required pair {pair}",
                          file=sys.stderr)
                else:
                    print(f"build: contrast check FAILED for {pair}: {ratio}:1 < {AA_MIN_RATIO}:1",
                          file=sys.stderr)
            raise SystemExit(1)

        # HTML structure: balanced tags, single h1, alt on all imgs.
        errors = validate_html(template)
        if errors:
            for err in errors:
                print(f"build: HTML structure check: {err}", file=sys.stderr)
            raise SystemExit(1)

    if out_path is not None:
        out = out_path
    else:
        out = REPO / "dist" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(template, encoding="utf-8")
    print(f"build: wrote {out} ({len(template)} bytes)")
    return template


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--theme", type=Path, default=None,
                        help="theme override CSS file (e.g. themes/forest.css)")
    parser.add_argument("--out", type=Path, default=None,
                        help="output path (default: dist/index.html)")
    parser.add_argument("--no-check", action="store_true",
                        help="skip anchor/contrast/HTML checks (not recommended)")
    args = parser.parse_args(argv)

    theme = args.theme
    if theme is not None and not theme.is_absolute():
        theme = (REPO / theme).resolve()
    build(theme_path=theme, out_path=args.out.resolve() if args.out else None,
          check=not args.no_check)
    return 0


if __name__ == "__main__":
    sys.exit(main())

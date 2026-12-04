"""Tests for tools/build.py — Python stdlib unittest, no dependencies.

Run with:  python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

import build as build_mod  # noqa: E402


class BuildOutputTest(unittest.TestCase):
    """The build must produce a valid single-file page."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="starter-landing-test-")
        cls.out = Path(cls.tmp) / "index.html"
        cls.html = build_mod.build(out_path=cls.out)

    def test_output_file_written(self):
        self.assertTrue(self.out.is_file())

    def test_output_is_single_file_with_inline_css_and_js(self):
        text = self.out.read_text(encoding="utf-8")
        self.assertIn("<style>", text)
        self.assertIn("<script>", text)
        self.assertIn(":root {", text)  # theme tokens inlined
        self.assertIn("IntersectionObserver", text)  # main.js inlined

    def test_no_unreplaced_placeholders(self):
        self.assertNotIn(build_mod.PLACEHOLDER_CSS, self.html)
        self.assertNotIn(build_mod.PLACEHOLDER_JS, self.html)

    def test_no_external_urls(self):
        # The single-file promise: no external scripts or images. The only
        # permitted external resources are the Google Fonts stylesheet links
        # (same loading approach as draftby-website), which degrade to the
        # system fallback stack in the tokens when the CDN is unavailable.
        src = self.out.read_text(encoding="utf-8")
        for link in re.findall(r'<link[^>]+href="(https?://[^"]+)"', src):
            self.assertRegex(link, r"^https://fonts\.(googleapis|gstatic)\.com(/|$)")
        self.assertNotRegex(src, r'<script[^>]+src="https?://')
        self.assertNotRegex(src, r'<img[^>]+src="https?://')

    def test_brand_font_tokens_present(self):
        text = self.out.read_text(encoding="utf-8")
        self.assertIn("--font-display:", text)
        self.assertIn("Archivo Black", text)
        self.assertIn("Space Grotesk", text)
        self.assertIn("Space Mono", text)

    def test_fluid_type_scale_uses_clamp(self):
        # DS v2: font sizes are clamp() tokens honoring user zoom.
        text = self.out.read_text(encoding="utf-8")
        for token in ("--text-xs", "--text-sm", "--text-base", "--text-lg",
                      "--text-xl", "--text-hero"):
            self.assertRegex(text, re.escape(token) + r":\s*clamp\(")

    def test_all_template_content_preserved(self):
        # Every section and key content element from the source template
        # must survive the build.
        for marker in (
            'id="top"', 'id="features"', 'id="pricing"', 'id="faq"',
            'id="contact"', 'skip-link', 'site-nav', 'nav-toggle',
            'hero-heading', 'features-grid', 'pricing-grid', 'faq-list',
            "Write more. Ship faster.", "logo-placeholder", "price-card",
            "prefers-color-scheme", "prefers-reduced-motion",
        ):
            self.assertIn(marker, self.html)

    def test_theming_anchors_preserved(self):
        # All documented CSS custom properties must be present.
        for token in ("--color-bg", "--color-accent", "--color-accent-text",
                      "--font-sans", "--space-1", "--max-width", "--radius"):
            self.assertIn(token + ":", self.html)


class AnchorCrossCheckTest(unittest.TestCase):
    """Every internal href="#..." must point at a defined id."""

    def test_all_internal_anchors_resolve(self):
        ids_defined, hrefs = build_mod.collect_anchors(self._built())
        broken = {h for h in hrefs if h not in ids_defined}
        self.assertEqual(broken, set())

    def _built(self):
        return build_mod.build(out_path=Path(self._tmp()) / "x.html")

    def _tmp(self):
        d = Path(tempfile.mkdtemp(prefix="starter-landing-anchor-"))
        return d


class ThemeSelectionTest(unittest.TestCase):
    """--theme must override tokens in the assembled output."""

    def test_theme_overrides_are_applied_last(self):
        html = build_mod.build(
            theme_path=REPO / "themes" / "tangerine.css",
            out_path=Path(tempfile.mkdtemp(prefix="t-")) / "index.html",
        )
        self.assertIn("--color-accent: #a84e00;", html)

    def test_default_theme_tokens_present(self):
        html = build_mod.build(out_path=Path(tempfile.mkdtemp(prefix="t-")) / "index.html")
        self.assertIn("--color-accent: #5a3de0;", html)

    def test_every_theme_builds_with_checks(self):
        # All shipped themes must pass anchor + contrast + HTML checks.
        for theme in sorted((REPO / "themes").glob("*.css")):
            with self.subTest(theme=theme.name):
                html = build_mod.build(theme_path=theme,
                                       out_path=Path(tempfile.mkdtemp(prefix="t-")) / "i.html")
                self.assertIn("--color-accent:", html)

    def test_missing_theme_is_usage_error(self):
        with self.assertRaises(SystemExit) as cm:
            build_mod.build(theme_path=Path("/nonexistent/theme.css"))
        self.assertEqual(cm.exception.code, 2)


class ThemeComboTest(unittest.TestCase):
    """DS v2: themes remap the accent only; all 6 combos pass contrast."""

    THEMES = ("default.css", "tangerine.css", "pink.css")
    # Structure tokens shared by every theme (accent remap must not touch these).
    STRUCTURE_TOKENS = (
        "--color-bg", "--color-surface", "--color-surface-2",
        "--color-text", "--color-text-muted", "--color-border",
        "--font-display", "--font-sans", "--font-mono",
        "--space-1", "--space-9", "--radius", "--shadow-card",
    )

    def test_all_theme_mode_combos_pass_contrast(self):
        # 3 accents x 2 modes = 6 valid combinations, all WCAG AA.
        # The checker runs on the assembled sheet (default + override),
        # exactly as tools/build.py does during a themed build.
        combos = 0
        for name in self.THEMES:
            css = (REPO / "themes" / "default.css").read_text(encoding="utf-8")
            if name != "default.css":
                css += "\n" + (REPO / "themes" / name).read_text(encoding="utf-8")
            failures = build_mod.check_contrast(css)
            self.assertEqual(failures, [], f"{name}: {failures}")
            combos += 1
        self.assertEqual(combos, 3)  # 3 themes x light+dark evaluated per file

    def test_themes_remap_accent_only(self):
        # Every theme file must keep structure tokens identical to default.
        for name in self.THEMES[1:]:
            css = (REPO / "themes" / name).read_text(encoding="utf-8")
            for token in self.STRUCTURE_TOKENS:
                tvals = re.findall(re.escape(token) + r":\s*([^;]+);", css)
                if tvals:  # override sheets should never redefine structure
                    self.fail(f"{name} redefines structure token {token}")

    def test_six_combos_differ_only_in_accent_tokens(self):
        # Union of every token that differs between themes must be accent-scoped.
        allowed = re.compile(r"--color-accent(-[\w-]+)?$")
        default_tokens = build_mod.parse_tokens(
            (REPO / "themes" / "default.css").read_text(encoding="utf-8"))
        for name in self.THEMES[1:]:
            tokens = build_mod.parse_tokens(
                (REPO / "themes" / name).read_text(encoding="utf-8"))
            for key, value in tokens.items():
                if default_tokens.get(key) != value:
                    self.assertRegex(key, allowed,
                                     f"{name} overrides non-accent token {key}")

    def test_theme_toggle_and_no_fouc_bootstrap_shipped(self):
        text = build_mod.build(out_path=Path(tempfile.mkdtemp(prefix="t-")) / "i.html")
        self.assertIn('data-theme', text)
        self.assertIn("localStorage.getItem(\"theme\")", text)
        self.assertIn("prefers-color-scheme: dark", text)
        self.assertIn("theme-toggle", text)


class TemplateSubstitutionTest(unittest.TestCase):
    """Template placeholders are replaced with real CSS/JS content."""

    def test_placeholder_replacement(self):
        html = build_mod.build(out_path=Path(tempfile.mkdtemp(prefix="t-")) / "index.html")
        style_start = html.index("<style>") + len("<style>")
        style_end = html.index("</style>")
        css = html[style_start:style_end]
        self.assertIn(".feature-card {", css)      # component CSS present
        self.assertNotIn("{{CSS}}", css)

        script_start = html.rindex("<script>") + len("<script>")
        script_end = html.rindex("</script>")
        js = html[script_start:script_end]
        self.assertIn("nav-toggle", js)
        self.assertNotIn("{{JS}}", js)


class ContrastCheckTest(unittest.TestCase):
    """The WCAG AA claim is backed by an automated contrast check."""

    def test_checker_accepts_current_tokens(self):
        css = build_mod.BASE_TOKENS.read_text(encoding="utf-8")
        self.assertEqual(build_mod.check_contrast(css), [])

    def test_checker_rejects_low_contrast_accent(self):
        css = ':root { --color-bg: #ffffff; --color-accent: #cccccc; }'
        self.assertTrue(build_mod.check_contrast(css))

    def test_ratio_math_known_values(self):
        self.assertAlmostEqual(build_mod.contrast_ratio((0, 0, 0), (255, 255, 255)), 21.0)
        self.assertLess(build_mod.contrast_ratio((200, 200, 200), (255, 255, 255)), 2.0)


class HtmlValidationTest(unittest.TestCase):
    """Semantic HTML assertions used by CI."""

    def test_built_page_passes_structure_check(self):
        html = build_mod.build(out_path=Path(tempfile.mkdtemp(prefix="t-")) / "index.html")
        self.assertEqual(build_mod.validate_html(html), [])

    def test_single_h1_enforced(self):
        self.assertIn("exactly 1 <h1>", " ".join(
            build_mod.validate_html("<html><h1>a</h1><h1>b</h1></html>")))

    def test_missing_img_alt_enforced(self):
        self.assertTrue(build_mod.validate_html('<html><img src="x.png"></html>'))

    def test_unbalanced_tags_detected(self):
        self.assertTrue(build_mod.validate_html("<html><div></p></html>"))


if __name__ == "__main__":
    unittest.main()

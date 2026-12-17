import unittest

from tests.helpers import ROOT  # noqa: F401  (sets sys.path)

import build_editorial
from profile_kit import svgkit
from profile_kit.theme import DARK, LIGHT, THEMES, contrast
from profile_kit.validate import svg_problems


class SvgSafetyTest(unittest.TestCase):
    def test_every_editorial_svg_passes(self):
        for name, body in build_editorial.render().items():
            with self.subTest(name=name):
                self.assertEqual(svg_problems(body), [])

    def test_committed_svgs_pass(self):
        files = sorted((ROOT / "assets").rglob("*.svg"))
        self.assertTrue(files)
        for path in files:
            with self.subTest(path=path.name):
                self.assertEqual(svg_problems(path.read_text(encoding="utf-8")), [])

    def test_text_is_escaped(self):
        doc = svgkit.document(10, 10, svgkit.text(1, 1, 'a < b & "c"'), title="x & <y>")
        self.assertEqual(svg_problems(doc), [])
        self.assertIn("a &lt; b &amp; &quot;c&quot;", doc)
        self.assertIn("x &amp; &lt;y&gt;", doc)

    def test_detects_unsafe_content(self):
        base = '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10" viewBox="0 0 10 10"><title>t</title>{}</svg>'
        cases = {
            "script": "<script>alert(1)</script>",
            "external": '<image href="https://example.com/x.png"/>',
            "href": '<a href="https://example.com"><text>x</text></a>',
            "font": '<text font-family="Inter">x</text>',
            "loop": "<style>.a{animation:x 1s infinite}@media (prefers-reduced-motion:reduce){.a{animation:none}}</style>",
            "motion": "<style>.a{animation:x 1s 1}</style>",
            "import": "<style>@import url(https://example.com/a.css);</style>",
            "handler": '<rect onload="x()" width="1" height="1"/>',
            "foreign": "<foreignObject><div/></foreignObject>",
        }
        for label, snippet in cases.items():
            with self.subTest(label=label):
                self.assertTrue(svg_problems(base.format(snippet)))
        self.assertTrue(svg_problems("<svg"))
        self.assertTrue(svg_problems('<svg xmlns="http://www.w3.org/2000/svg" width="5" height="10" viewBox="0 0 10 10"><title>t</title></svg>'))

    def test_header_light_runs_once_and_starts_hidden(self):
        header = build_editorial.render()["header-dark.svg"]
        self.assertIn("stroke-dashoffset:14", header)          # static state: light hidden
        self.assertIn(" 1 both", header)                        # one iteration
        self.assertIn("prefers-reduced-motion:reduce", header)
        self.assertNotIn("infinite", header)
        self.assertIn("Marlon Santini", header)                 # name is real text from frame one

    def test_output_is_byte_stable(self):
        self.assertEqual(build_editorial.render(), build_editorial.render())


class ContrastTest(unittest.TestCase):
    def test_text_tokens_are_readable(self):
        for theme in THEMES:
            with self.subTest(theme=theme.name):
                self.assertGreaterEqual(contrast(theme.text, theme.page), 7)
                self.assertGreaterEqual(contrast(theme.text_2, theme.page), 4.5)
                self.assertGreaterEqual(contrast(theme.text_3, theme.page), 4.5)
                self.assertGreaterEqual(contrast(theme.accent_text, theme.page), 4.5)
                self.assertGreaterEqual(contrast(theme.accent, theme.page), 3)

    def test_on_accent_labels(self):
        self.assertGreaterEqual(contrast(DARK.page, DARK.accent), 4.5)
        self.assertGreaterEqual(contrast("#ffffff", LIGHT.accent), 3)  # 32 px bold labels


if __name__ == "__main__":
    unittest.main()

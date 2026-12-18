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

    def test_only_header_loops_and_respects_reduced_motion(self):
        for name, svg in build_editorial.render().items():
            if name in ("header-light.svg", "header-dark.svg"):
                self.assertIn("sway 4s ease-in-out infinite", svg)
                self.assertIn("flow 4s linear infinite", svg)
                self.assertIn("prefers-reduced-motion:reduce", svg)
                self.assertIn(".lt,.fire{animation:none}", svg)
                self.assertIn("Marlon Santini", svg)
                self.assertTrue(svg_problems(svg.replace("4s ease-in-out", "1s linear")))
            else:
                self.assertNotIn("infinite", svg)

    def test_header_loop_is_seamless_four_seconds(self):
        header = build_editorial.render()["header-dark.svg"]
        self.assertIn("0%,100%{transform:none}", header)                 # sway ends where it starts
        self.assertIn("@keyframes flow{0%{stroke-dashoffset:25;opacity:0}", header)
        self.assertIn("100%{stroke-dashoffset:-115;opacity:0}", header)  # light fades out, then restarts hidden
        self.assertIn("stroke-dasharray:24 116", header)                  # 24+116 = 140 = the offset travelled
        self.assertNotIn(" 1 both", header)                               # no single-pass animation left

    def test_static_headers_have_no_animation(self):
        rendered = build_editorial.render()
        for name in ("header-dark-static.svg", "header-light-static.svg"):
            with self.subTest(name=name):
                svg = rendered[name]
                self.assertNotIn("<style", svg)
                self.assertNotIn("animation", svg)
                self.assertNotIn("@keyframes", svg)
                self.assertNotIn('class="lt"', svg)

    def test_only_the_animated_headers_loop_among_committed_svgs(self):
        looping = {"header-dark.svg", "header-light.svg"}
        for path in sorted((ROOT / "assets").rglob("*.svg")):
            with self.subTest(path=path.name):
                svg = path.read_text(encoding="utf-8")
                if path.name in looping:
                    self.assertIn("infinite", svg)
                    self.assertIn("prefers-reduced-motion:reduce", svg)
                else:
                    self.assertNotIn("infinite", svg)

    def test_header_text_is_the_same_in_every_variant(self):
        import re
        rendered = build_editorial.render()
        texts = {name: re.findall(r"<text[^>]*>(.*?)</text>", rendered[name])
                 for name in ("header-dark.svg", "header-light.svg",
                              "header-dark-static.svg", "header-light-static.svg")}
        self.assertEqual(texts["header-dark.svg"], ["Marlon", "Santini"])
        for name, found in texts.items():
            with self.subTest(name=name):
                self.assertEqual(found, ["Marlon", "Santini"])
                self.assertIn("<title id=\"t\">Marlon Santini</title>", rendered[name])

    def test_validator_rejects_other_looping_styles(self):
        header = build_editorial.render()["header-dark.svg"]
        self.assertEqual(svg_problems(header), [])
        self.assertTrue(svg_problems(header.replace("flow 4s linear infinite", "flow 2s linear infinite")))
        self.assertTrue(svg_problems(header.replace("@media (prefers-reduced-motion:reduce){.lt,.fire{animation:none}.lt{opacity:0}}", "")))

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

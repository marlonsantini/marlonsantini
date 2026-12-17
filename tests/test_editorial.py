"""Checks on the editorial art and on how the READMEs use it (Missões 06 e 07)."""
import dataclasses
import re
import unittest
import xml.etree.ElementTree as ET

from tests.helpers import FIXTURES, ROOT

import build_editorial
from profile_kit import art, charts, content, data, dynamic
from profile_kit.theme import LIGHT, THEMES, contrast
from profile_kit.validate import svg_problems

SVG = "{http://www.w3.org/2000/svg}"


def text_sizes(svg: str) -> list[float]:
    root = ET.fromstring(svg)
    return [float(t.get("font-size")) for t in root.iter(SVG + "text")]


class EditorialArtTest(unittest.TestCase):
    def setUp(self):
        self.files = build_editorial.render()

    def test_expected_files(self):
        expected = {f"header-{t.name}{s}.svg" for t in THEMES for s in ("", "-static")}
        expected |= {f"pipocaclub-{t.name}-{lang}.svg" for t in THEMES for lang in content.LANGS}
        self.assertEqual(set(self.files), expected)

    def test_no_small_type(self):
        # 58 units are about 14 px in the README column of a 360 px phone.
        for name, body in self.files.items():
            with self.subTest(name=name):
                sizes = text_sizes(body)
                self.assertTrue(sizes)
                self.assertGreaterEqual(min(sizes), art.MIN_TYPE)

    def test_header_has_only_the_name(self):
        for theme in THEMES:
            body = self.files[f"header-{theme.name}.svg"]
            words = [t.text for t in ET.fromstring(body).iter(SVG + "text")]
            self.assertEqual(" ".join(words), content.NAME)
            self.assertNotIn(content.ROLE, body)

    def test_static_header_is_the_same_drawing_without_light(self):
        for theme in THEMES:
            animated = self.files[f"header-{theme.name}.svg"]
            static = self.files[f"header-{theme.name}-static.svg"]
            self.assertEqual(svg_problems(static), [])
            self.assertNotIn("<style", static)
            self.assertNotIn('class="lt"', static)
            self.assertIn('class="lt"', animated)
            ridges = lambda s: [p for p in re.findall(r"<path [^>]*>", s) if 'class="lt"' not in p]
            self.assertEqual(ridges(animated), ridges(static))

    def test_feature_answers_with_the_next_episode(self):
        for theme in THEMES:
            for lang in content.LANGS:
                body = self.files[f"pipocaclub-{theme.name}-{lang}.svg"]
                c = content.FEATURE[lang]
                with self.subTest(theme=theme.name, lang=lang):
                    self.assertIn(c["episode"], body)
                    self.assertIn(c["progress"], body)
                    self.assertNotRegex(body, r">E\d+<")             # no tiny episode labels
                    self.assertRegex(c["alt"], r"^(Illustration|Ilustração):")
        self.assertEqual(content.FEATURE["en"]["episode"], "S2 E6")
        self.assertEqual(content.FEATURE["pt-BR"]["episode"], "T2 E6")

    def test_progress_marks_are_not_colour_only(self):
        body = self.files["pipocaclub-light-en.svg"]
        self.assertEqual(body.count('l6 6 12-13'), 5)                   # a check mark on each watched episode
        self.assertGreaterEqual(contrast("#ffffff", LIGHT.accent), 3)   # graphics on orange

    def test_light_ridges_are_visible(self):
        self.assertGreaterEqual(contrast(LIGHT.ridge_2, LIGHT.page), 2.5)
        self.assertGreaterEqual(contrast(LIGHT.ridge, LIGHT.page), 1.5)


class ReadmeLayoutTest(unittest.TestCase):
    def setUp(self):
        self.docs = {lang: (ROOT / name).read_text(encoding="utf-8")
                     for lang, name in (("en", "README.md"), ("pt-BR", "README.pt-BR.md"))}

    def test_header_serves_a_static_image_for_reduced_motion(self):
        for lang, md in self.docs.items():
            pic = md[md.index("<picture>"):md.index("</picture>")]
            sources = re.findall(r'<source media="([^"]+)" srcset="([^"]+)">', pic)
            with self.subTest(lang=lang):
                self.assertEqual(sources[:2], [
                    ("(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)",
                     "assets/editorial/header-dark-static.svg"),
                    ("(prefers-reduced-motion: reduce) and (prefers-color-scheme: light)",
                     "assets/editorial/header-light-static.svg"),
                ])
                self.assertEqual(sources[2], ("(prefers-color-scheme: dark)", "assets/editorial/header-dark.svg"))

    def test_essentials_are_text(self):
        must = {"en": ("Marlon Santini", "Senior Android Engineer", "Kotlin", "Jetpack Compose",
                       "Kotlin Multiplatform", "linkedin.com/in/marlonsantini"),
                "pt-BR": ("Marlon Santini", "engenheiro Android sênior", "Kotlin", "Jetpack Compose",
                          "Kotlin Multiplatform", "linkedin.com/in/marlonsantini")}
        for lang, md in self.docs.items():
            prose = re.sub(r"<picture>.*?</picture>", "", md, flags=re.S)
            for word in must[lang]:
                with self.subTest(lang=lang, word=word):
                    self.assertIn(word, prose)

    def test_product_links_come_before_the_technical_text(self):
        for lang, md in self.docs.items():
            with self.subTest(lang=lang):
                play = md.index("play.google.com/store/apps/details?id=br.com.fingerfire.pipocaclub")
                self.assertLess(play, md.index("pipocaclub-light"))
                self.assertLess(play, md.index("Kotlin Multiplatform para" if lang == "pt-BR"
                                               else "I use Kotlin Multiplatform"))

    def test_no_unavailable_store_links_or_exposed_backend(self):
        for lang, md in self.docs.items():
            with self.subTest(lang=lang):
                self.assertNotIn("fingerfire.com.valorant", md)
                self.assertNotIn("fingerfire.com.overwatch", md)
                self.assertNotIn("marlonsantini/nodejs", md)
                self.assertNotIn("views-to-compose", md)

    def test_valoguide_before_and_after_is_about_one_app(self):
        for md in self.docs.values():
            section = md[md.index("### [ValoGuide]"):md.index("### [OverGuide]")]
            self.assertIn("2023", section)
            self.assertIn("2026", section)
            self.assertNotIn("OverGuide", section)
            self.assertIn("e2cc9ef98581e691d807950aa2a651a2a6bc2e41", section)


    def test_valoguide_filter_sentence(self):
        self.assertIn("Tap the selected role again to clear the filter.", self.docs["en"])
        self.assertIn("Toque novamente na função selecionada para limpar o filtro.", self.docs["pt-BR"])

    def test_pipocaclub_art_is_capped_on_desktop_only(self):
        # A fixed width shrinks the art in the 846 px desktop column; GitHub's max-width: 100%
        # keeps it at the full column on phones, where the column is narrower than 640 px.
        for lang, md in self.docs.items():
            with self.subTest(lang=lang):
                self.assertRegex(md, rf'<img src="assets/editorial/pipocaclub-light-{lang}.svg" width="640"')
        desktop_column, header_w, feature_w = 846, 1200, 1200
        name_px = 128 * desktop_column / header_w
        episode_px = art.EPISODE_TYPE * 640 / feature_w
        self.assertLessEqual(episode_px, name_px)
        self.assertGreaterEqual(art.EPISODE_TYPE * 294 / feature_w, 2 * 14)   # still large at 360 px

    def test_no_repeated_deep_link(self):
        for lang, md in self.docs.items():
            with self.subTest(lang=lang):
                self.assertEqual(md.count("pipocaclub#arquitetura"), 1)


class ActivityBlockTest(unittest.TestCase):
    """Missão 07: summary as text above the chart, method in <details>, full-size links."""

    def setUp(self):
        raw = (FIXTURES / "calendar_sparse.json").read_text(encoding="utf-8")
        cal = data.calendar_from_json(raw)
        # readme_block refuses synthetic data; build the same calendar marked as real, in memory only.
        self.cal = dataclasses.replace(cal, synthetic=False)

    def test_layout(self):
        for lang in content.LANGS:
            with self.subTest(lang=lang):
                block = dynamic.readme_block(lang, self.cal, None)
                summary = charts.summary_sentence(self.cal, lang)
                chart = block.index("contributions-3d-light")
                details = block.index("<details>")
                self.assertLess(block.index(summary), chart)
                self.assertLess(chart, details)
                note = dynamic._TEXT[lang]["note"]
                self.assertGreater(block.index(note), details)
                for theme in THEMES:
                    self.assertIn(f"(assets/dynamic/contributions-3d-{theme.name}-{lang}.svg)", block)
                self.assertNotIn("below", block)
                self.assertNotIn("abaixo", block)

    def test_synthetic_data_is_still_refused(self):
        raw = (FIXTURES / "calendar_sparse.json").read_text(encoding="utf-8")
        self.assertEqual(dynamic.readme_block("en", data.calendar_from_json(raw), None), "")


class SparseCalendarTest(unittest.TestCase):
    """A second synthetic shape: mostly empty, one isolated peak, recent activity."""

    def setUp(self):
        raw = (FIXTURES / "calendar_sparse.json").read_text(encoding="utf-8")
        self.cal = data.calendar_from_json(raw)

    def test_fixture_is_marked_and_valid(self):
        self.assertTrue(self.cal.synthetic)
        data.validate_calendar(self.cal)
        zeros = sum(1 for d in self.cal.days if d.count == 0)
        self.assertGreater(zeros, 300)

    def test_levels_keep_the_peak_and_the_quiet_days_apart(self):
        levels = data.levels(self.cal)
        peak = max(self.cal.days, key=lambda d: d.count)
        self.assertEqual(levels[peak.date], 4)
        for d in self.cal.days:
            if d.count == 0:
                self.assertEqual(levels[d.date], 0)
            else:
                self.assertGreaterEqual(levels[d.date], 1)

    def test_charts_render_labelled_and_safe(self):
        for theme in THEMES:
            for lang in content.LANGS:
                with self.subTest(theme=theme.name, lang=lang):
                    svg = charts.calendar_3d(self.cal, theme, lang)
                    self.assertEqual(svg_problems(svg), [])
                    self.assertIn(content.CHARTS[lang]["synthetic"], svg)
                    self.assertEqual(svg_problems(charts.calendar_2d(self.cal, theme, lang)), [])

    def test_summary_reads_the_shape(self):
        s = data.summarize(self.cal)
        self.assertEqual(s.busiest.count, 54)
        en = charts.summary_sentence(self.cal, "en")
        self.assertIn("on 48 of 364 days", en)
        self.assertIn("with 54", en)


if __name__ == "__main__":
    unittest.main()

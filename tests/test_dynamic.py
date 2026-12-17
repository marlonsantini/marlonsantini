import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.helpers import FIXTURES, ROOT, make_calendar

from profile_kit import dynamic
from profile_kit.data import DataError, calendar_to_json, languages_from_json, languages_to_json


def fake_repo(tmp: Path) -> Path:
    """The READMEs as they were before the first real run: same text, empty activity block.

    The real READMEs carry the published block once the workflow has run, so tests that
    describe the first activation must not depend on the repository's current state.
    """
    for rel in dynamic.READMES.values():
        md = (ROOT / rel).read_text(encoding="utf-8")
        (tmp / rel.name).write_text(dynamic.inject(md, ""), encoding="utf-8", newline="\n")
    return tmp


def stage(tmp: Path, cal=None, langs=None, extra: dict | None = None) -> Path:
    s = tmp / "staging"
    s.mkdir(exist_ok=True)
    if cal is not None:
        (s / "calendar.json").write_text(calendar_to_json(cal), encoding="utf-8")
    if langs is not None:
        (s / "languages.json").write_text(languages_to_json(langs), encoding="utf-8")
    for name, body in (extra or {}).items():
        (s / name).write_text(body, encoding="utf-8")
    return s


def real_langs():
    langs = languages_from_json((FIXTURES / "languages_sample.json").read_text(encoding="utf-8"))
    return langs.__class__(langs.bytes_by_language, langs.repo_count, langs.excluded, synthetic=False)


def snapshot(root: Path) -> dict:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*")
            if p.is_file() and "staging" not in p.parts}


class ApplyTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = fake_repo(Path(self._tmp.name))
        self.log = []

    def tearDown(self):
        self._tmp.cleanup()

    def apply(self, staging):
        return dynamic.apply(self.root, staging, log=self.log.append)

    def test_first_run_activates_section_and_second_run_is_identical(self):
        cal = make_calendar(counts={5: 3, 99: 12})
        staging = stage(self.root, cal, real_langs())
        changed = self.apply(staging)
        self.assertIn("README.md", changed)
        self.assertIn("assets/dynamic/contributions-3d-dark-en.svg", changed)
        self.assertTrue(set(changed) <= dynamic.allowed_paths())
        readme = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertIn("## GitHub activity", readme)
        self.assertIn("contributions visible on the calendar", readme)
        pt = (self.root / "README.pt-BR.md").read_text(encoding="utf-8")
        self.assertIn("## Atividade no GitHub", pt)
        before = snapshot(self.root)
        self.assertEqual(self.apply(stage(self.root, cal, real_langs())), [])
        self.assertEqual(snapshot(self.root), before)  # byte-identical

    def test_invalid_calendar_keeps_last_good_files(self):
        good = make_calendar(counts={1: 1})
        self.apply(stage(self.root, good))
        before = snapshot(self.root)
        staging = stage(self.root)
        (staging / "calendar.json").write_text('{"kind": "contribution-calendar", "days": []}', encoding="utf-8")
        self.assertEqual(self.apply(staging), [])
        self.assertEqual(snapshot(self.root), before)
        self.assertTrue(any("calendar rejected" in m for m in self.log))

    def test_partial_failure_updates_only_valid_dataset(self):
        good = make_calendar(counts={1: 1})
        self.apply(stage(self.root, good))
        staging = stage(self.root, langs=real_langs())
        changed = self.apply(staging)
        self.assertTrue(all("contributions" not in c and "calendar" not in c for c in changed))
        self.assertIn("assets/dynamic/languages-dark-en.svg", changed)

    def test_synthetic_is_never_published(self):
        staging = stage(self.root, make_calendar(counts={1: 1}, synthetic=True))
        self.assertEqual(self.apply(staging), [])
        self.assertNotIn("## GitHub activity", (self.root / "README.md").read_text(encoding="utf-8"))

    def test_unexpected_staged_file_aborts(self):
        before = snapshot(self.root)
        staging = stage(self.root, make_calendar(), extra={"evil.svg": "<svg/>"})
        with self.assertRaises(DataError):
            self.apply(staging)
        self.assertEqual(snapshot(self.root), before)

    def test_without_data_the_section_stays_out(self):
        self.assertEqual(self.apply(stage(self.root)), [])
        for rel in dynamic.READMES.values():
            text = (self.root / rel).read_text(encoding="utf-8")
            self.assertIn(f"{dynamic.START}\n{dynamic.END}", text)

    def test_published_state_is_a_fixed_point(self):
        """Re-applying the data already in assets/dynamic changes nothing (daily idempotence)."""
        published = ROOT / dynamic.DYNAMIC_DIR
        if not (published / dynamic.CALENDAR_JSON).exists():
            self.skipTest("no published data yet")
        for rel in dynamic.READMES.values():
            shutil.copy(ROOT / rel, self.root / rel.name)
        shutil.copytree(published, self.root / dynamic.DYNAMIC_DIR)
        staging = stage(self.root)
        for name in (dynamic.CALENDAR_JSON, dynamic.LANGUAGES_JSON):
            shutil.copy(published / name, staging / name)
        before = snapshot(self.root)
        self.assertEqual(self.apply(staging), [])
        self.assertEqual(snapshot(self.root), before)


class BlockTest(unittest.TestCase):
    def test_markers_must_be_well_formed(self):
        with self.assertRaises(DataError):
            dynamic.inject("no markers", "x")
        with self.assertRaises(DataError):
            dynamic.inject(f"{dynamic.END}{dynamic.START}", "x")
        with self.assertRaises(DataError):
            dynamic.inject(f"{dynamic.START}{dynamic.START}{dynamic.END}", "x")

    def test_inject_is_idempotent(self):
        text = f"a\n{dynamic.START}\n{dynamic.END}\nb"
        block = dynamic.readme_block("en", make_calendar(counts={2: 2}), None)
        once = dynamic.inject(text, block)
        self.assertEqual(dynamic.inject(once, block), once)
        self.assertEqual(dynamic.inject(once, ""), text)

    def test_allowlist_is_narrow(self):
        for path in dynamic.allowed_paths():
            self.assertTrue(path.startswith("assets/dynamic/") or path in {"README.md", "README.pt-BR.md"}, path)


if __name__ == "__main__":
    unittest.main()

import datetime as dt
import unittest

from tests.helpers import ROOT, make_calendar

import build_dynamic
from profile_kit import public_calendar
from profile_kit.data import DataError

WORKFLOW = ROOT / ".github" / "workflows" / "profile-data-check.yml"


def fake_page(counts: dict[dt.date, int]) -> str:
    """Synthetic HTML shaped like the public calendar page."""
    cells, tips = [], []
    for i, (day, n) in enumerate(sorted(counts.items())):
        cid = f"contribution-day-component-{i % 7}-{i // 7}"
        cells.append(f'<td tabindex="0" data-ix="{i}" data-date="{day.isoformat()}" id="{cid}" data-level="0"></td>')
        label = "No contributions" if n == 0 else f"{n:,} contribution{'s' if n != 1 else ''}"
        tips.append(f'<tool-tip id="t{i}" for="{cid}" popover="manual">{label} on {day:%B} {day.day}.</tool-tip>')
    return "<table>" + "".join(cells) + "</table>" + "".join(tips)


class PublicCalendarTest(unittest.TestCase):
    def test_parses_counts_and_plurals(self):
        cal = make_calendar(counts={0: 1, 1: 1234, 5: 2})
        page = fake_page({d.date: d.count for d in cal.days})
        parsed = public_calendar.parse(page)
        self.assertEqual(parsed[cal.days[0].date], 1)
        self.assertEqual(parsed[cal.days[1].date], 1234)
        self.assertEqual(parsed[cal.days[2].date], 0)
        self.assertEqual(build_dynamic.compare_with_public(cal, parsed), [])

    def test_detects_differences(self):
        cal = make_calendar(counts={3: 4})
        public = {d.date: d.count for d in cal.days}
        public[cal.days[3].date] = 5
        del public[cal.days[9].date]
        diff = build_dynamic.compare_with_public(cal, public)
        self.assertEqual(len(diff), 2)

    def test_rejects_partial_or_unexpected_pages(self):
        with self.assertRaises(DataError):
            public_calendar.parse("<html>nothing here</html>")
        cal = make_calendar()
        page = fake_page({d.date: d.count for d in cal.days}).replace("No contributions", "Nada", 1)
        with self.assertRaises(DataError):
            public_calendar.parse(page)


class CheckWorkflowTest(unittest.TestCase):
    def test_is_read_only(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^permissions:\n  contents: read$")
        self.assertNotIn("contents: write", text)
        self.assertNotIn("secrets.", text)
        self.assertNotIn("upload-artifact", text)
        self.assertNotIn("git push", text)
        self.assertNotIn("pull_request_target", text)
        self.assertIn("persist-credentials: false", text)
        self.assertIn("git diff --exit-code", text)


if __name__ == "__main__":
    unittest.main()

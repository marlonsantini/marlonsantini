import datetime as dt
import unittest

from tests.helpers import make_calendar

from profile_kit import charts
from profile_kit.data import (Calendar, DataError, Day, calendar_from_json, calendar_to_json, levels, summarize,
                              validate_calendar, window_for)
from profile_kit.theme import THEMES
from profile_kit.validate import svg_problems


class WindowTest(unittest.TestCase):
    def test_ends_on_last_finished_saturday(self):
        start, end = window_for(dt.date(2026, 12, 17))  # Thursday
        self.assertEqual(end, dt.date(2026, 12, 12))
        self.assertEqual(start, dt.date(2025, 12, 14))
        self.assertEqual(start.weekday(), 6)

    def test_saturday_excludes_itself(self):
        _, end = window_for(dt.date(2026, 12, 12))
        self.assertEqual(end, dt.date(2026, 12, 5))

    def test_sunday_uses_yesterday(self):
        _, end = window_for(dt.date(2026, 12, 13))
        self.assertEqual(end, dt.date(2026, 12, 12))

    def test_same_week_same_window(self):
        windows = {window_for(dt.date(2026, 12, d)) for d in range(13, 20)}
        self.assertEqual(len(windows), 1)

    def test_leap_year(self):
        cal = make_calendar(dt.date(2028, 3, 10), {})
        self.assertIn(dt.date(2028, 2, 29), [d.date for d in cal.days])
        validate_calendar(cal)


class ValidationTest(unittest.TestCase):
    def test_empty_calendar_is_valid_and_renders(self):
        cal = validate_calendar(make_calendar())
        self.assertEqual(cal.total, 0)
        self.assertEqual(set(levels(cal).values()), {0})
        s = summarize(cal)
        self.assertIsNone(s.busiest)
        for theme in THEMES:
            for lang in ("en", "pt-BR"):
                self.assertEqual(svg_problems(charts.calendar_3d(cal, theme, lang)), [])
                self.assertEqual(svg_problems(charts.calendar_2d(cal, theme, lang)), [])
        self.assertIn("0 contributions", charts.summary_sentence(cal, "en"))

    def test_isolated_peak(self):
        cal = make_calendar(counts={100: 50})
        lv = levels(cal)
        self.assertEqual(lv[cal.days[100].date], 4)
        self.assertEqual(sum(1 for v in lv.values() if v), 1)
        self.assertEqual(charts.bar_height(50, 50), charts.MAX_H)
        self.assertEqual(charts.bar_height(0, 50), 0)
        self.assertEqual(summarize(cal).busiest, cal.days[100])
        svg = charts.calendar_3d(cal, THEMES[0], "en")
        self.assertIn("peak · 50", svg)

    def test_rejects_gaps_and_bad_counts(self):
        cal = make_calendar()
        with self.assertRaises(DataError):
            validate_calendar(Calendar(cal.start, cal.end, cal.days[:-1]))
        broken = list(cal.days)
        broken[5] = Day(broken[5].date, -1)
        with self.assertRaises(DataError):
            validate_calendar(Calendar(cal.start, cal.end, tuple(broken)))
        swapped = list(cal.days)
        swapped[3], swapped[4] = swapped[4], swapped[3]
        with self.assertRaises(DataError):
            validate_calendar(Calendar(cal.start, cal.end, tuple(swapped)))
        with self.assertRaises(DataError):
            validate_calendar(Calendar(cal.start + dt.timedelta(days=1), cal.end, cal.days))

    def test_boundary_days(self):
        cal = make_calendar(counts={0: 3, 363: 4})
        self.assertEqual(cal.days[0].date, cal.start)
        self.assertEqual(cal.days[-1].date, cal.end)
        self.assertEqual(cal.days[-1].date.weekday(), 5)
        self.assertEqual(summarize(cal).longest_streak, 1)

    def test_json_round_trip_is_stable(self):
        cal = make_calendar(counts={1: 2, 2: 3})
        raw = calendar_to_json(cal)
        self.assertEqual(calendar_to_json(calendar_from_json(raw)), raw)

    def test_streak_and_ties(self):
        cal = make_calendar(counts={10: 5, 11: 5, 12: 1, 40: 5})
        s = summarize(cal)
        self.assertEqual(s.longest_streak, 3)
        self.assertEqual(s.busiest.date, cal.days[10].date)  # earliest wins a tie


class DrawOrderTest(unittest.TestCase):
    def test_back_to_front(self):
        order = charts.draw_order(make_calendar())
        depth = [w * charts.WY + d * charts.DY for w, d in order]
        self.assertEqual(depth, sorted(depth))
        self.assertEqual(len(order), 364)
        index = {cell: i for i, cell in enumerate(order)}
        # A cell is always drawn before the neighbours in front of it.
        for w in range(51):
            for d in range(6):
                self.assertLess(index[(w, d)], index[(w + 1, d)])
                self.assertLess(index[(w, d)], index[(w, d + 1)])

    def test_charts_are_deterministic(self):
        cal = make_calendar(counts={i: (i * 7) % 11 for i in range(364)})
        for theme in THEMES:
            self.assertEqual(charts.calendar_3d(cal, theme, "pt-BR"), charts.calendar_3d(cal, theme, "pt-BR"))


if __name__ == "__main__":
    unittest.main()

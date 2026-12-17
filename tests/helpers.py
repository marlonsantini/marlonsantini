"""Shared helpers for tests. Everything here is synthetic."""

from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from profile_kit.data import Calendar, Day, window_for  # noqa: E402

FIXTURES = ROOT / "tests" / "fixtures"


def make_calendar(today: dt.date = dt.date(2026, 12, 17), counts: dict[int, int] | None = None,
                  synthetic: bool = False) -> Calendar:
    start, end = window_for(today)
    counts = counts or {}
    days = tuple(Day(start + dt.timedelta(days=i), counts.get(i, 0)) for i in range(364))
    return Calendar(start, end, days, synthetic=synthetic)


def graphql_payload(cal: Calendar, extra_before: int = 0, drop: int | None = None, total_delta: int = 0) -> dict:
    """Shape of the GitHub GraphQL response, optionally with outside days or a gap."""
    days = [{"date": d.date.isoformat(), "contributionCount": d.count} for d in cal.days]
    for i in range(1, extra_before + 1):
        days.insert(0, {"date": (cal.start - dt.timedelta(days=i)).isoformat(), "contributionCount": 7})
    if drop is not None:
        del days[drop]
    weeks = [{"contributionDays": days[i : i + 7]} for i in range(0, len(days), 7)]
    total = sum(d.count for d in cal.days) + total_delta
    return {"data": {"user": {"contributionsCollection": {"contributionCalendar": {
        "totalContributions": total, "weeks": weeks}}}}}


class FakeTransport:
    """Replays queued (status, headers, body) answers and records requests."""

    def __init__(self, answers):
        self.answers = list(answers)
        self.requests = []

    def __call__(self, req, timeout):
        self.requests.append(req)
        if not self.answers:
            raise AssertionError("unexpected request " + req.full_url)
        status, headers, body = self.answers.pop(0)
        if isinstance(body, Exception):
            raise body
        if not isinstance(body, (bytes, bytearray)):
            body = json.dumps(body).encode("utf-8")
        return status, headers, body

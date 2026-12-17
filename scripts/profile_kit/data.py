"""Typed data for the dynamic section, plus validation and summaries.

Nothing here talks to the network. `collect.py` fetches, this module decides
whether what came back is complete and sane.
"""

from __future__ import annotations

import datetime as dt
import json
import math
from dataclasses import dataclass, field

WEEKS = 52
DAYS = WEEKS * 7


class DataError(ValueError):
    """Raised when fetched data is incomplete or inconsistent."""


@dataclass(frozen=True)
class Day:
    date: dt.date
    count: int


@dataclass(frozen=True)
class Calendar:
    start: dt.date   # always a Sunday
    end: dt.date     # always the following Saturday, 52 weeks later
    days: tuple[Day, ...]
    synthetic: bool = False

    @property
    def total(self) -> int:
        return sum(d.count for d in self.days)

    @property
    def max(self) -> int:
        return max((d.count for d in self.days), default=0)


@dataclass(frozen=True)
class Languages:
    bytes_by_language: tuple[tuple[str, int], ...]  # sorted, largest first
    repo_count: int
    excluded: tuple[str, ...] = field(default_factory=tuple)
    synthetic: bool = False

    @property
    def total(self) -> int:
        return sum(b for _, b in self.bytes_by_language)


def window_for(today: dt.date) -> tuple[dt.date, dt.date]:
    """52 complete weeks, Sunday to Saturday, ending on the last finished Saturday.

    Today is never included, so a run in the middle of a day cannot publish a
    half-counted day, and runs within the same week produce the same window.
    """
    days_since_saturday = (today.weekday() - 5) % 7 or 7
    end = today - dt.timedelta(days=days_since_saturday)
    start = end - dt.timedelta(days=DAYS - 1)
    return start, end


def validate_calendar(cal: Calendar) -> Calendar:
    if cal.start.weekday() != 6:
        raise DataError("calendar must start on a Sunday")
    if (cal.end - cal.start).days != DAYS - 1:
        raise DataError("calendar must span exactly 52 weeks")
    if len(cal.days) != DAYS:
        raise DataError(f"expected {DAYS} days, got {len(cal.days)}")
    expected = cal.start
    for day in cal.days:
        if day.date != expected:
            raise DataError(f"missing or out-of-order day near {expected.isoformat()}")
        if not isinstance(day.count, int) or isinstance(day.count, bool) or day.count < 0:
            raise DataError(f"invalid count on {day.date.isoformat()}")
        if day.count > 10_000:
            raise DataError(f"implausible count on {day.date.isoformat()}")
        expected += dt.timedelta(days=1)
    return cal


def validate_languages(langs: Languages) -> Languages:
    if langs.repo_count <= 0:
        raise DataError("no public repositories counted")
    seen = set()
    for name, size in langs.bytes_by_language:
        if not name or len(name) > 40 or name in seen:
            raise DataError("invalid language name")
        if not isinstance(size, int) or size <= 0:
            raise DataError(f"invalid byte count for {name}")
        seen.add(name)
    if langs.total <= 0:
        raise DataError("no language bytes")
    return langs


def levels(cal: Calendar) -> dict[dt.date, int]:
    """Map each day to 0..4 on the same square-root scale as the bar heights.

    Quartiles (GitHub's approach) put a lone peak at level 1 when it is the
    only active day; a scale relative to the busiest day keeps it at 4.
    """
    peak = cal.max
    out = {}
    for d in cal.days:
        if d.count <= 0 or peak <= 0:
            out[d.date] = 0
        else:
            out[d.date] = 1 + min(3, int(4 * math.sqrt(d.count / peak) - 1e-9))
    return out


@dataclass(frozen=True)
class Summary:
    start: dt.date
    end: dt.date
    total: int
    active_days: int
    longest_streak: int
    busiest: Day | None


def summarize(cal: Calendar) -> Summary:
    active = [d for d in cal.days if d.count > 0]
    best = run = 0
    for d in cal.days:
        run = run + 1 if d.count > 0 else 0
        best = max(best, run)
    busiest = None
    if active:
        # Highest count; earliest date wins ties so the result is stable.
        busiest = min(active, key=lambda d: (-d.count, d.date))
    return Summary(cal.start, cal.end, cal.total, len(active), best, busiest)


# --- JSON round trip (committed alongside the SVGs so charts can be re-rendered) ---

def calendar_to_json(cal: Calendar) -> str:
    """Stable JSON with one day per line, so daily diffs stay small and readable."""
    head = {
        "kind": "contribution-calendar",
        "source": ("SYNTHETIC fixture for tests and labelled local previews" if cal.synthetic
                   else "GitHub GraphQL API, user.contributionsCollection.contributionCalendar"),
        "start": cal.start.isoformat(),
        "end": cal.end.isoformat(),
        "synthetic": cal.synthetic,
    }
    lines = ["{"]
    for key in sorted(head):
        lines.append(f" {json.dumps(key)}: {json.dumps(head[key], ensure_ascii=False)},")
    lines.append(' "days": [')
    rows = [f'  ["{d.date.isoformat()}", {d.count}]' for d in cal.days]
    lines.append(",\n".join(rows))
    lines.append(" ]")
    lines.append("}")
    return "\n".join(lines) + "\n"


def calendar_from_json(raw: str) -> Calendar:
    obj = json.loads(raw)
    if obj.get("kind") != "contribution-calendar":
        raise DataError("not a calendar file")
    days = tuple(Day(dt.date.fromisoformat(d), c) for d, c in obj["days"])
    cal = Calendar(
        dt.date.fromisoformat(obj["start"]),
        dt.date.fromisoformat(obj["end"]),
        days,
        synthetic=bool(obj.get("synthetic", False)),
    )
    return validate_calendar(cal)


def languages_to_json(langs: Languages) -> str:
    payload = {
        "kind": "public-languages",
        "source": "GitHub REST API, /users/{user}/repos and /repos/{owner}/{repo}/languages",
        "repo_count": langs.repo_count,
        "excluded": list(langs.excluded),
        "synthetic": langs.synthetic,
        "bytes": [[n, b] for n, b in langs.bytes_by_language],
    }
    return json.dumps(payload, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def languages_from_json(raw: str) -> Languages:
    obj = json.loads(raw)
    if obj.get("kind") != "public-languages":
        raise DataError("not a languages file")
    langs = Languages(
        tuple((n, b) for n, b in obj["bytes"]),
        obj["repo_count"],
        tuple(obj.get("excluded", [])),
        synthetic=bool(obj.get("synthetic", False)),
    )
    return validate_languages(langs)


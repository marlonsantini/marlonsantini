"""Reference reading of the public contribution calendar, for verification only.

The page at https://github.com/users/{login}/contributions is what any logged-out
visitor sees, including private contributions that the owner chose to show
anonymously. It is used to check that the API data matches what is already
public. It is never the source of published charts: those come from the API.
"""

from __future__ import annotations

import datetime as dt
import re
import urllib.parse
import urllib.request

from .data import DataError

PAGE = "https://github.com/users/{login}/contributions"

_CELL = re.compile(r"<td\b[^>]*>", re.S)
_ATTR = re.compile(r'([\w-]+)="([^"]*)"')
_TIP = re.compile(r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', re.S)
_COUNT = re.compile(r"^\s*(No|\d[\d,]*) contributions?\b")


def parse(html: str) -> dict[dt.date, int]:
    """Map each calendar day to its count, using the accessible tooltip text."""
    date_by_id = {}
    for tag in _CELL.findall(html):
        attrs = dict(_ATTR.findall(tag))
        if "data-date" in attrs and "id" in attrs:
            date_by_id[attrs["id"]] = attrs["data-date"]
    counts: dict[dt.date, int] = {}
    for target, label in _TIP.findall(html):
        if target not in date_by_id:
            continue
        m = _COUNT.match(label)
        if not m:
            raise DataError("unexpected tooltip text in public calendar")
        value = 0 if m.group(1) == "No" else int(m.group(1).replace(",", ""))
        counts[dt.date.fromisoformat(date_by_id[target])] = value
    if len(counts) < 300:
        raise DataError("public calendar page did not contain a full year")
    return counts


def fetch(login: str, timeout: float = 20) -> dict[dt.date, int]:
    url = PAGE.format(login=urllib.parse.quote(login))
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-verifier"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (fixed https host)
        return parse(resp.read().decode("utf-8", errors="replace"))

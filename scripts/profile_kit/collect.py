"""Read-only collection from the official GitHub API.

- Calendar: GraphQL `user.contributionsCollection.contributionCalendar`, the
  same aggregation GitHub shows on the public profile.
- Languages: REST, own public repositories only, forks and the profile repo
  excluded, every page followed.

The token is optional for REST and required for GraphQL. In Actions it is the
workflow's GITHUB_TOKEN with `contents: read`; never a personal token. Errors
never include the token or response bodies, only status and a short reason.
"""

from __future__ import annotations

import datetime as dt
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Callable

from .data import Calendar, DataError, Day, Languages, validate_calendar, validate_languages, window_for

API = "https://api.github.com"
USER_AGENT = "profile-readme-generator"
TIMEOUT = 20
RETRIES = 2


class CollectError(RuntimeError):
    """Network, HTTP or API failure. Safe to print."""


Transport = Callable[[urllib.request.Request, float], tuple[int, dict, bytes]]


def urllib_transport(req: urllib.request.Request, timeout: float) -> tuple[int, dict, bytes]:
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (fixed https host)
            return resp.status, {k.lower(): v for k, v in resp.headers.items()}, resp.read()
    except urllib.error.HTTPError as err:
        return err.code, {k.lower(): v for k, v in (err.headers or {}).items()}, b""


class GitHub:
    def __init__(self, token: str | None = None, transport: Transport = urllib_transport,
                 sleep: Callable[[float], None] = time.sleep):
        self._token = token or None
        self._transport = transport
        self._sleep = sleep

    def _request(self, method: str, url: str, body: dict | None = None) -> tuple[dict, object]:
        if not url.startswith(API + "/"):
            raise CollectError("refusing to call a host other than api.github.com")
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": USER_AGENT,
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        data = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        path = urllib.parse.urlsplit(url).path
        last = "unknown error"
        for attempt in range(RETRIES + 1):
            req = urllib.request.Request(url, data=data, method=method, headers=headers)
            try:
                status, resp_headers, raw = self._transport(req, TIMEOUT)
            except (urllib.error.URLError, TimeoutError, OSError) as err:
                last = f"network error on {path}: {type(err).__name__}"
                self._sleep(2 * (attempt + 1))
                continue
            if status == 200:
                try:
                    return resp_headers, json.loads(raw.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    raise CollectError(f"invalid JSON from {path}") from None
            if status in (403, 429) and resp_headers.get("x-ratelimit-remaining") == "0":
                raise CollectError(f"rate limited on {path}")
            if status in (401, 403, 404):
                raise CollectError(f"HTTP {status} on {path}")
            last = f"HTTP {status} on {path}"
            if status >= 500:
                self._sleep(2 * (attempt + 1))
                continue
            break
        raise CollectError(last)

    def get(self, url: str) -> tuple[dict, object]:
        return self._request("GET", url)

    def graphql(self, query: str, variables: dict) -> dict:
        if not self._token:
            raise CollectError("GraphQL needs a token (GITHUB_TOKEN in Actions)")
        _, payload = self._request("POST", API + "/graphql", {"query": query, "variables": variables})
        if not isinstance(payload, dict):
            raise CollectError("unexpected GraphQL payload")
        if payload.get("errors"):
            kinds = sorted({str(e.get("type", "ERROR")) for e in payload["errors"] if isinstance(e, dict)})
            raise CollectError("GraphQL error: " + ", ".join(kinds or ["ERROR"]))
        data = payload.get("data")
        if not isinstance(data, dict):
            raise CollectError("GraphQL response without data")
        return data


CALENDAR_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
""".strip()


def collect_calendar(gh: GitHub, login: str, today: dt.date) -> Calendar:
    start, end = window_for(today)
    data = gh.graphql(CALENDAR_QUERY, {
        "login": login,
        "from": f"{start.isoformat()}T00:00:00Z",
        "to": f"{end.isoformat()}T23:59:59Z",
    })
    try:
        cal = data["user"]["contributionsCollection"]["contributionCalendar"]
        weeks = cal["weeks"]
        total = cal["totalContributions"]
    except (KeyError, TypeError):
        raise DataError("calendar missing from response") from None
    days: dict[dt.date, int] = {}
    for week in weeks:
        for day in week.get("contributionDays", []):
            try:
                date = dt.date.fromisoformat(day["date"])
                count = day["contributionCount"]
            except (KeyError, TypeError, ValueError):
                raise DataError("malformed calendar day") from None
            if start <= date <= end:
                days[date] = count
    ordered = tuple(Day(d, days[d]) for d in sorted(days))
    calendar = validate_calendar(Calendar(start, end, ordered))
    if calendar.total != total:
        raise DataError("calendar total does not match its days (partial response?)")
    return calendar


RESTRICTED_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) { restrictedContributionsCount }
  }
}
""".strip()


def restricted_count(gh: GitHub, login: str, today: dt.date) -> int:
    """How many contributions in the window come from private work, shown anonymously."""
    start, end = window_for(today)
    data = gh.graphql(RESTRICTED_QUERY, {
        "login": login,
        "from": f"{start.isoformat()}T00:00:00Z",
        "to": f"{end.isoformat()}T23:59:59Z",
    })
    try:
        value = data["user"]["contributionsCollection"]["restrictedContributionsCount"]
    except (KeyError, TypeError):
        raise DataError("restrictedContributionsCount missing") from None
    if not isinstance(value, int) or value < 0:
        raise DataError("invalid restrictedContributionsCount")
    return value


def _next_link(headers: dict) -> str | None:
    link = headers.get("link", "")
    for part in link.split(","):
        section = part.split(";")
        if len(section) < 2:
            continue
        url = section[0].strip().strip("<>")
        if any(s.strip() == 'rel="next"' for s in section[1:]):
            return url if url.startswith(API + "/") else None
    return None


def list_public_repos(gh: GitHub, login: str, max_pages: int = 20) -> list[dict]:
    url = f"{API}/users/{urllib.parse.quote(login)}/repos?type=owner&per_page=100&sort=full_name"
    repos: list[dict] = []
    pages = 0
    while url:
        pages += 1
        if pages > max_pages:
            raise DataError("too many pages of repositories")
        headers, payload = gh.get(url)
        if not isinstance(payload, list):
            raise DataError("repository list is not a list")
        repos.extend(r for r in payload if isinstance(r, dict))
        url = _next_link(headers)
    return repos


def collect_languages(gh: GitHub, login: str) -> Languages:
    repos = list_public_repos(gh, login)
    excluded: list[str] = []
    counted = 0
    totals: dict[str, int] = {}
    for repo in sorted(repos, key=lambda r: str(r.get("name", "")).lower()):
        name = str(repo.get("name", ""))
        owner = str((repo.get("owner") or {}).get("login", ""))
        if repo.get("private") or owner.lower() != login.lower():
            continue  # never counted, never named
        if repo.get("fork"):
            excluded.append(f"{name} (fork)")
            continue
        if name.lower() == login.lower():
            excluded.append(f"{name} (profile repository)")
            continue
        _, langs = gh.get(f"{API}/repos/{urllib.parse.quote(login)}/{urllib.parse.quote(name)}/languages")
        if not isinstance(langs, dict):
            raise DataError(f"languages for {name} are not an object")
        counted += 1
        for lang, size in langs.items():
            if not isinstance(size, int) or size < 0:
                raise DataError(f"invalid size for {lang} in {name}")
            if size:
                totals[str(lang)] = totals.get(str(lang), 0) + size
    ordered = tuple(sorted(totals.items(), key=lambda kv: (-kv[1], kv[0])))
    return validate_languages(Languages(ordered, counted, tuple(excluded)))

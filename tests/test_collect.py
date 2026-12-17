import datetime as dt
import unittest
import urllib.error

from tests.helpers import FakeTransport, graphql_payload, make_calendar

from profile_kit.collect import API, CollectError, GitHub, collect_calendar, collect_languages
from profile_kit.data import DataError

TODAY = dt.date(2026, 12, 17)
TOKEN = "ghs_test_value_never_printed"


def gh(answers, token=TOKEN):
    transport = FakeTransport(answers)
    return GitHub(token=token, transport=transport, sleep=lambda s: None), transport


class CalendarCollectTest(unittest.TestCase):
    def test_success_filters_days_outside_window(self):
        cal = make_calendar(TODAY, {0: 2, 50: 9})
        client, transport = gh([(200, {}, graphql_payload(cal, extra_before=3))])
        got = collect_calendar(client, "someone", TODAY)
        self.assertEqual(got.days, cal.days)
        req = transport.requests[0]
        self.assertEqual(req.full_url, API + "/graphql")
        self.assertEqual(req.get_header("Authorization"), "Bearer " + TOKEN)

    def test_partial_calendar_is_rejected(self):
        cal = make_calendar(TODAY)
        client, _ = gh([(200, {}, graphql_payload(cal, drop=40))])
        with self.assertRaises(DataError):
            collect_calendar(client, "someone", TODAY)

    def test_total_mismatch_is_rejected(self):
        cal = make_calendar(TODAY, {3: 1})
        client, _ = gh([(200, {}, graphql_payload(cal, total_delta=5))])
        with self.assertRaises(DataError):
            collect_calendar(client, "someone", TODAY)

    def test_graphql_errors(self):
        client, _ = gh([(200, {}, {"errors": [{"type": "FORBIDDEN", "message": "Resource not accessible"}]})])
        with self.assertRaises(CollectError) as ctx:
            collect_calendar(client, "someone", TODAY)
        self.assertIn("FORBIDDEN", str(ctx.exception))
        client, _ = gh([(200, {}, {"data": {"user": None}})])
        with self.assertRaises(DataError):
            collect_calendar(client, "someone", TODAY)

    def test_graphql_needs_token(self):
        client, _ = gh([], token=None)
        with self.assertRaises(CollectError):
            collect_calendar(client, "someone", TODAY)

    def test_api_unavailable_retries_then_fails_without_leaking(self):
        client, transport = gh([(502, {}, b""), (503, {}, b""), (500, {}, b"")])
        with self.assertRaises(CollectError) as ctx:
            collect_calendar(client, "someone", TODAY)
        self.assertEqual(len(transport.requests), 3)
        self.assertNotIn(TOKEN, str(ctx.exception))

    def test_timeout_and_rate_limit(self):
        err = urllib.error.URLError("timed out")
        client, _ = gh([(0, {}, err), (0, {}, err), (0, {}, err)])
        with self.assertRaises(CollectError):
            collect_calendar(client, "someone", TODAY)
        client, _ = gh([(403, {"x-ratelimit-remaining": "0"}, b"")])
        with self.assertRaises(CollectError) as ctx:
            collect_calendar(client, "someone", TODAY)
        self.assertIn("rate limited", str(ctx.exception))

    def test_invalid_json(self):
        client, _ = gh([(200, {}, b"<html>")])
        with self.assertRaises(CollectError):
            collect_calendar(client, "someone", TODAY)


def repo(name, fork=False, private=False, owner="someone"):
    return {"name": name, "fork": fork, "private": private, "owner": {"login": owner}}


class LanguagesCollectTest(unittest.TestCase):
    def test_paginates_and_excludes(self):
        page2 = f"{API}/user/1/repos?page=2"
        answers = [
            (200, {"link": f'<{page2}>; rel="next", <{page2}>; rel="last"'},
             [repo("Alpha"), repo("someone"), repo("Forked", fork=True)]),
            (200, {}, [repo("beta"), repo("Hidden", private=True), repo("Other", owner="else")]),
            (200, {}, {"Kotlin": 100, "Java": 5}),
            (200, {}, {"Kotlin": 50, "JavaScript": 40, "CSS": 0}),
        ]
        client, transport = gh(answers)
        langs = collect_languages(client, "someone")
        self.assertEqual(langs.bytes_by_language, (("Kotlin", 150), ("JavaScript", 40), ("Java", 5)))
        self.assertEqual(langs.repo_count, 2)
        self.assertEqual(langs.excluded, ("Forked (fork)", "someone (profile repository)"))
        urls = [r.full_url for r in transport.requests]
        self.assertFalse(any("Hidden" in u or "Other" in u for u in urls))

    def test_next_link_to_other_host_is_ignored(self):
        answers = [
            (200, {"link": '<https://evil.example/repos?page=2>; rel="next"'}, [repo("Alpha")]),
            (200, {}, {"Kotlin": 1}),
        ]
        client, transport = gh(answers)
        collect_languages(client, "someone")
        self.assertEqual(len(transport.requests), 2)

    def test_no_public_repos(self):
        client, _ = gh([(200, {}, [repo("someone")])])
        with self.assertRaises(DataError):
            collect_languages(client, "someone")


if __name__ == "__main__":
    unittest.main()

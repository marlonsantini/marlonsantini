"""Dynamic data: contribution calendar and languages in public code.

Usage:
  python scripts/build_dynamic.py collect --staging DIR [--login marlonsantini] [--today YYYY-MM-DD]
      Read-only. Fetches from the GitHub API, validates, renders once as a
      dry run and writes JSON to DIR (keep DIR outside the repo).
      Uses GITHUB_TOKEN from the environment when present (needed for the
      calendar, which comes from GraphQL). Exit 0 if at least one dataset is
      valid, 1 if none is.

  python scripts/build_dynamic.py apply --staging DIR
      Re-validates the staged JSON, renders the SVGs with this repo's code,
      checks every file and only then replaces assets/dynamic/* and the
      README activity block. Invalid data is skipped; the last good files stay.

  python scripts/build_dynamic.py verify [--login marlonsantini] [--today YYYY-MM-DD]
      Read-only check for pull requests: fetches the calendar from the API and
      compares it day by day with the public calendar page a logged-out visitor
      sees. Writes nothing to the repo; prints a summary (and appends it to
      $GITHUB_STEP_SUMMARY when present). Exit 1 on mismatch or API refusal.

  python scripts/build_dynamic.py preview --out DIR [--fixture tests/fixtures/calendar_sample.json]
      Local preview with SYNTHETIC data, labelled as such inside each image.
      Writes only to DIR. Never use it to publish.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

from profile_kit import dynamic
from profile_kit import public_calendar
from profile_kit.collect import CollectError, GitHub, collect_calendar, collect_languages, restricted_count
from profile_kit.data import DataError, calendar_from_json, calendar_to_json, languages_from_json, languages_to_json
from profile_kit.validate import svg_problems

ROOT = Path(__file__).resolve().parent.parent


def _inside_repo(path: Path) -> bool:
    try:
        path.resolve().relative_to(ROOT)
        return True
    except ValueError:
        return False


def cmd_collect(args) -> int:
    staging = Path(args.staging)
    if _inside_repo(staging):
        print("error: --staging must be outside the repository", file=sys.stderr)
        return 2
    staging.mkdir(parents=True, exist_ok=True)
    today = dt.date.fromisoformat(args.today) if args.today else dt.datetime.now(dt.timezone.utc).date()
    gh = GitHub(token=os.environ.get("GITHUB_TOKEN"))
    status = {}

    try:
        cal = collect_calendar(gh, args.login, today)
        files = dynamic.calendar_files(cal)
        bad = [n for n, body in files.items() if svg_problems(body)]
        if bad:
            raise DataError("rendered calendar failed validation: " + ", ".join(bad))
        (staging / dynamic.CALENDAR_JSON).write_text(calendar_to_json(cal), encoding="utf-8", newline="\n")
        status["calendar"] = f"ok: {cal.start} to {cal.end}"
    except (CollectError, DataError) as err:
        status["calendar"] = f"failed: {err}"
        print(f"::warning::calendar not updated: {err}")

    try:
        langs = collect_languages(gh, args.login)
        files = dynamic.language_files(langs)
        bad = [n for n, body in files.items() if svg_problems(body)]
        if bad:
            raise DataError("rendered languages failed validation: " + ", ".join(bad))
        (staging / dynamic.LANGUAGES_JSON).write_text(languages_to_json(langs), encoding="utf-8", newline="\n")
        status["languages"] = f"ok: {langs.repo_count} repositories"
    except (CollectError, DataError) as err:
        status["languages"] = f"failed: {err}"
        print(f"::warning::languages not updated: {err}")

    (staging / "status.json").write_text(json.dumps(status, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    for key, value in sorted(status.items()):
        print(f"{key}: {value}")
    return 0 if any(v.startswith("ok") for v in status.values()) else 1


def cmd_apply(args) -> int:
    staging = Path(args.staging)
    if not staging.is_dir():
        print("error: staging folder not found", file=sys.stderr)
        return 2
    try:
        changed = dynamic.apply(ROOT, staging)
    except DataError as err:
        print(f"::error::nothing applied: {err}")
        return 1
    for path in changed:
        print(f"changed: {path}")
    if not changed:
        print("no changes")
    return 0


def compare_with_public(cal, public: dict) -> list[str]:
    """Days where the API and the public page disagree, as short strings."""
    out = []
    for day in cal.days:
        seen = public.get(day.date)
        if seen is None:
            out.append(f"{day.date}: missing on public page")
        elif seen != day.count:
            out.append(f"{day.date}: api {day.count} vs public {seen}")
    return out


def cmd_verify(args) -> int:
    today = dt.date.fromisoformat(args.today) if args.today else dt.datetime.now(dt.timezone.utc).date()
    gh = GitHub(token=os.environ.get("GITHUB_TOKEN"))
    lines = ["### Profile data: read-only verification", ""]
    code = 0
    try:
        cal = collect_calendar(gh, args.login, today)
        lines.append(f"- API calendar: {cal.start} to {cal.end}, {cal.total} contributions on "
                     f"{sum(1 for d in cal.days if d.count)} days (GraphQL, workflow token).")
        try:
            restricted = restricted_count(gh, args.login, today)
            lines.append(f"- Private contributions shown anonymously in that window (restrictedContributionsCount): {restricted}.")
        except (CollectError, DataError) as err:
            lines.append(f"- restrictedContributionsCount unavailable: {err}")
        bad = [n for n, body in dynamic.calendar_files(cal).items() if svg_problems(body)]
        lines.append(f"- Rendered calendar SVGs: {'all valid' if not bad else 'INVALID: ' + ', '.join(bad)}.")
        code |= 1 if bad else 0
        try:
            public = public_calendar.fetch(args.login)
            diff = compare_with_public(cal, public)
            if diff:
                code = 1
                lines.append(f"- Public calendar page: **{len(diff)} day(s) differ**, e.g. " + "; ".join(diff[:5]))
            else:
                lines.append("- Public calendar page: every day matches what a logged-out visitor sees.")
        except (OSError, DataError) as err:
            lines.append(f"- Public calendar page could not be read: {type(err).__name__}: {err}")
    except (CollectError, DataError) as err:
        code = 1
        lines.append(f"- API calendar refused or invalid: {err}. Nothing was written; the published "
                     "files stay as they are. Do not widen permissions automatically.")
    try:
        langs = collect_languages(gh, args.login)
        lines.append(f"- Languages: {langs.repo_count} public repositories counted; excluded: {', '.join(langs.excluded) or 'none'}.")
    except (CollectError, DataError) as err:
        lines.append(f"- Languages unavailable: {err}")
    text = "\n".join(lines) + "\n"
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(text)
    return code


def cmd_preview(args) -> int:
    out = Path(args.out)
    if _inside_repo(out):
        print("error: previews are written outside the repository", file=sys.stderr)
        return 2
    out.mkdir(parents=True, exist_ok=True)
    cal = calendar_from_json(Path(args.fixture).read_text(encoding="utf-8"))
    if not cal.synthetic:
        print("error: preview only accepts fixtures marked synthetic", file=sys.stderr)
        return 2
    files = dynamic.calendar_files(cal)
    if args.languages:
        langs = languages_from_json(Path(args.languages).read_text(encoding="utf-8"))
        files.update(dynamic.language_files(langs))
    for name, body in sorted(files.items()):
        (out / name).write_text(body, encoding="utf-8", newline="\n")
    for lang, rel in dynamic.READMES.items():
        block = dynamic.readme_block(lang, cal.__class__(cal.start, cal.end, cal.days, synthetic=False),
                                     langs if args.languages else None)
        (out / f"activity-block-{lang}.md").write_text(block + "\n", encoding="utf-8", newline="\n")
    print(f"synthetic preview written to {out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("collect")
    p.add_argument("--staging", required=True)
    p.add_argument("--login", default="marlonsantini")
    p.add_argument("--today")
    p = sub.add_parser("apply")
    p.add_argument("--staging", required=True)
    p = sub.add_parser("verify")
    p.add_argument("--login", default="marlonsantini")
    p.add_argument("--today")
    p = sub.add_parser("preview")
    p.add_argument("--out", required=True)
    p.add_argument("--fixture", default=str(ROOT / "tests" / "fixtures" / "calendar_sample.json"))
    p.add_argument("--languages")
    args = parser.parse_args(argv)
    return {"collect": cmd_collect, "apply": cmd_apply, "verify": cmd_verify, "preview": cmd_preview}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())

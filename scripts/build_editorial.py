"""Regenerate the editorial art (header, PipocaClub, Views → Compose).

Usage:
  python scripts/build_editorial.py           write assets/editorial/*.svg
  python scripts/build_editorial.py --check   exit 1 if any file is missing or stale

Run it after changing scripts/profile_kit/{content,theme,art}.py.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from profile_kit import art, content
from profile_kit.theme import THEMES
from profile_kit.validate import svg_problems

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "editorial"


def render() -> dict[str, str]:
    files: dict[str, str] = {}
    for theme in THEMES:
        files[f"header-{theme.name}.svg"] = art.header(theme)
        for lang in content.LANGS:
            files[f"pipocaclub-{theme.name}-{lang}.svg"] = art.feature(theme, lang)
            files[f"views-to-compose-{theme.name}-{lang}.svg"] = art.compare(theme, lang)
    return files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="only report stale or missing files")
    args = parser.parse_args(argv)

    files = render()
    failed = False
    for name, body in sorted(files.items()):
        problems = svg_problems(body)
        if problems:
            print(f"error: {name}: {'; '.join(problems)}", file=sys.stderr)
            failed = True
    if failed:
        return 1

    if args.check:
        stale = []
        for name, body in sorted(files.items()):
            path = OUT / name
            if not path.exists() or path.read_text(encoding="utf-8") != body:
                stale.append(name)
        extra = sorted(p.name for p in OUT.glob("*.svg") if p.name not in files) if OUT.exists() else []
        for name in stale:
            print(f"stale: assets/editorial/{name}")
        for name in extra:
            print(f"unexpected: assets/editorial/{name}")
        if stale or extra:
            print("Run: python scripts/build_editorial.py", file=sys.stderr)
            return 1
        print(f"editorial art is up to date ({len(files)} files)")
        return 0

    OUT.mkdir(parents=True, exist_ok=True)
    written = 0
    for name, body in sorted(files.items()):
        path = OUT / name
        if path.exists() and path.read_text(encoding="utf-8") == body:
            continue
        path.write_text(body, encoding="utf-8", newline="\n")
        written += 1
        print(f"wrote assets/editorial/{name}")
    print(f"{written} file(s) changed, {len(files) - written} unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())

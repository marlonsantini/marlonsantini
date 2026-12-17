"""Verify everything that ends up on the profile page.

Usage:
  python scripts/check.py                     offline checks (used in CI)
  python scripts/check.py --online            also request every public link
  python scripts/check.py --print-allowlist   existing paths the workflow may commit

Offline checks: SVG safety and accessibility, editorial art freshness,
README images and relative links, EN/PT-BR parity, dynamic folder allowlist
and the activity block matching the committed data.
"""

from __future__ import annotations

import argparse
import sys
import urllib.error
import urllib.request
from pathlib import Path

import build_editorial
from profile_kit import dynamic
from profile_kit.data import DataError
from profile_kit.validate import parity_problems, readme_facts, readme_problems, svg_problems

ROOT = Path(__file__).resolve().parent.parent


def offline() -> list[str]:
    problems: list[str] = []
    for svg in sorted((ROOT / "assets").rglob("*.svg")):
        for p in svg_problems(svg.read_text(encoding="utf-8")):
            problems.append(f"{svg.relative_to(ROOT).as_posix()}: {p}")

    if build_editorial.main(["--check"]) != 0:
        problems.append("editorial art is stale: run python scripts/build_editorial.py")

    texts = {}
    for lang, rel in dynamic.READMES.items():
        md = (ROOT / rel).read_text(encoding="utf-8")
        texts[lang] = md
        problems += [f"{rel}: {p}" for p in readme_problems(md, ROOT)]
    problems += [f"parity: {p}" for p in parity_problems(texts["en"], texts["pt-BR"])]

    dyn = ROOT / dynamic.DYNAMIC_DIR
    if dyn.exists():
        extra = sorted(p.name for p in dyn.iterdir() if p.name not in dynamic.allowed_files())
        problems += [f"assets/dynamic: unexpected file {n}" for n in extra]
    try:
        cal, langs = dynamic.load_current(ROOT)
    except (DataError, ValueError, KeyError) as err:
        problems.append(f"assets/dynamic: invalid data ({err})")
        cal = langs = None
    if cal is not None and cal.synthetic:
        problems.append("assets/dynamic: synthetic calendar must never be committed")
    if langs is not None and langs.synthetic:
        problems.append("assets/dynamic: synthetic languages must never be committed")
    for lang, md in texts.items():
        try:
            expected = dynamic.inject(md, dynamic.readme_block(lang, cal, langs))
        except DataError as err:
            problems.append(f"{dynamic.READMES[lang]}: {err}")
            continue
        if expected != md:
            problems.append(f"{dynamic.READMES[lang]}: activity block does not match assets/dynamic data")
    return problems


def online(texts: list[str]) -> list[str]:
    urls = sorted({u for md in texts for u in readme_facts(md)["links"] if u.startswith("https://")})
    problems = []
    for url in urls:
        req = urllib.request.Request(url.split("#")[0], method="GET",
                                     headers={"User-Agent": "Mozilla/5.0 (profile link check)"})
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:  # noqa: S310
                status = resp.status
        except urllib.error.HTTPError as err:
            status = err.code
        except (urllib.error.URLError, TimeoutError, OSError) as err:
            problems.append(f"{url}: {type(err).__name__}")
            continue
        print(f"{status} {url}")
        if status >= 400:
            problems.append(f"{url}: HTTP {status}")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--online", action="store_true")
    parser.add_argument("--print-allowlist", action="store_true")
    args = parser.parse_args(argv)

    if args.print_allowlist:
        for rel in sorted(dynamic.allowed_paths()):
            if (ROOT / rel).exists():
                print(rel)
        return 0

    problems = offline()
    if args.online:
        problems += online([(ROOT / r).read_text(encoding="utf-8") for r in dynamic.READMES.values()])
    for p in problems:
        print(f"problem: {p}")
    if problems:
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Dynamic section: render charts from validated data and swap them in safely.

Flow (also used by the workflow):
  collect  → JSON in a staging folder (outside the repo)
  apply    → re-validate JSON, render SVGs into a temporary folder, validate
             every file, then replace files one by one with os.replace.
If anything fails before the swap, the last good files stay untouched.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

from . import charts, content
from .data import (
    Calendar,
    DataError,
    Languages,
    calendar_from_json,
    calendar_to_json,
    languages_from_json,
    languages_to_json,
)
from .theme import THEMES
from .validate import svg_problems

DYNAMIC_DIR = Path("assets/dynamic")
CALENDAR_JSON = "calendar.json"
LANGUAGES_JSON = "languages.json"
READMES = {"en": Path("README.md"), "pt-BR": Path("README.pt-BR.md")}
START, END = "<!-- activity:start -->", "<!-- activity:end -->"


def calendar_files(cal: Calendar) -> dict[str, str]:
    out = {}
    for lang in content.LANGS:
        for theme in THEMES:
            out[f"contributions-3d-{theme.name}-{lang}.svg"] = charts.calendar_3d(cal, theme, lang)
            out[f"contributions-2d-{theme.name}-{lang}.svg"] = charts.calendar_2d(cal, theme, lang)
    return out


def language_files(langs: Languages) -> dict[str, str]:
    return {
        f"languages-{theme.name}-{lang}.svg": charts.languages_chart(langs, theme, lang)
        for lang in content.LANGS
        for theme in THEMES
    }


def allowed_files() -> set[str]:
    names = {CALENDAR_JSON, LANGUAGES_JSON}
    for lang in content.LANGS:
        for theme in THEMES:
            names |= {
                f"contributions-3d-{theme.name}-{lang}.svg",
                f"contributions-2d-{theme.name}-{lang}.svg",
                f"languages-{theme.name}-{lang}.svg",
            }
    return names


def allowed_paths() -> set[str]:
    """Every path the publishing job may write, relative to the repo root."""
    return {f"{DYNAMIC_DIR.as_posix()}/{n}" for n in allowed_files()} | {p.as_posix() for p in READMES.values()}


# ---------------------------------------------------------------- README block

_TEXT = {
    "en": {
        "heading": "## GitHub activity",
        "note": ("The total covers everything my public GitHub calendar shows, not commits alone. The period "
                 "is 52 complete weeks, Sunday to Saturday, so it can differ from GitHub's last-year figure. "
                 "When private contributions are enabled in the profile settings, GitHub includes them as "
                 "anonymous counts. The data comes from GitHub's official API."),
        "lead": "Counted by GitHub: commits, pull requests, issues and reviews. Updated daily.",
        "more": "How it is counted, flat calendar and languages",
        "full": "Full-size chart",
        "dark": "dark theme",
        "light": "light theme",
        "view_3d": "3D view",
        "view_2d": "flat view",
        "langs_note": ("Bytes of code in my own public repositories as reported by GitHub. "
                       "It describes public code, not experience or time spent."),
    },
    "pt-BR": {
        "heading": "## Atividade no GitHub",
        "note": ("O total cobre tudo o que o meu calendário público do GitHub mostra, não só commits. O período "
                 "tem 52 semanas completas, de domingo a sábado, por isso pode diferir do número do último ano "
                 "mostrado pelo GitHub. Quando as contribuições privadas estão ativadas nas configurações do perfil, "
                 "o GitHub as inclui como contagem anônima. Os dados vêm da API oficial do GitHub."),
        "lead": "Contadas pelo GitHub: commits, pull requests, issues e revisões. Atualizadas diariamente.",
        "more": "Como é contado, calendário plano e linguagens",
        "full": "Gráfico em tamanho original",
        "dark": "tema escuro",
        "light": "tema claro",
        "view_3d": "vista 3D",
        "view_2d": "vista plana",
        "langs_note": ("Bytes de código nos meus repositórios públicos próprios, como o GitHub informa. "
                       "Descreve código público, não experiência nem tempo de trabalho."),
    },
}


def _picture(base: str, lang: str, alt: str) -> str:
    dark = f"{DYNAMIC_DIR.as_posix()}/{base}-dark-{lang}.svg"
    light = f"{DYNAMIC_DIR.as_posix()}/{base}-light-{lang}.svg"
    alt = alt.replace('"', "&quot;")
    return (
        "<picture>\n"
        f'  <source media="(prefers-color-scheme: dark)" srcset="{dark}">\n'
        f'  <img src="{light}" width="100%" alt="{alt}">\n'
        "</picture>"
    )


def readme_block(lang: str, cal: Calendar | None, langs: Languages | None) -> str:
    """Markdown between the markers. Empty when there is no real calendar yet."""
    if cal is None or cal.synthetic:
        return ""
    t = _TEXT[lang]
    labels = content.CHARTS[lang]
    summary = charts.summary_sentence(cal, lang)
    period = f"{charts.fmt_date(cal.start, lang)} – {charts.fmt_date(cal.end, lang)}"
    full = (f"<sub>{t['full']}: [{t['dark']}]({DYNAMIC_DIR.as_posix()}/contributions-3d-dark-{lang}.svg) · "
            f"[{t['light']}]({DYNAMIC_DIR.as_posix()}/contributions-3d-light-{lang}.svg)</sub>")
    lines = [
        t["heading"],
        "",
        summary,
        "",
        f"<sub>{t['lead']}</sub>",
        "",
        _picture("contributions-3d", lang, f"{labels['calendar_title']}, {t['view_3d']}: {period}."),
        "",
        full,
        "",
        "<details>",
        f"<summary>{t['more']}</summary>",
        "",
        f"<sub>{t['note']}</sub>",
        "",
        _picture("contributions-2d", lang, f"{labels['calendar_title']}, {t['view_2d']}: {period}."),
        "",
    ]
    if langs is not None and not langs.synthetic:
        lines += [
            _picture("languages", lang, labels["langs_title"]),
            "",
            f"<sub>{t['langs_note']}</sub>",
            "",
        ]
    lines.append("</details>")
    return "\n".join(lines)


def inject(readme: str, block: str) -> str:
    if readme.count(START) != 1 or readme.count(END) != 1 or readme.index(START) > readme.index(END):
        raise DataError("README markers missing or malformed")
    head, rest = readme.split(START, 1)
    _, tail = rest.split(END, 1)
    inner = f"\n{block}\n" if block else "\n"
    return f"{head}{START}{inner}{END}{tail}"


# ---------------------------------------------------------------- apply

def _write_text(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")


def load_current(root: Path) -> tuple[Calendar | None, Languages | None]:
    d = root / DYNAMIC_DIR
    cal = langs = None
    if (d / CALENDAR_JSON).exists():
        cal = calendar_from_json((d / CALENDAR_JSON).read_text(encoding="utf-8"))
    if (d / LANGUAGES_JSON).exists():
        langs = languages_from_json((d / LANGUAGES_JSON).read_text(encoding="utf-8"))
    return cal, langs


def apply(root: Path, staging: Path, log=print) -> list[str]:
    """Promote staged JSON to the repo. Returns the relative paths that changed."""
    root = root.resolve()
    unexpected = sorted(p.name for p in staging.iterdir() if p.name not in {CALENDAR_JSON, LANGUAGES_JSON, "status.json"})
    if unexpected:
        raise DataError("unexpected files in staging: " + ", ".join(unexpected))

    current_cal, current_langs = load_current(root)
    new_cal = new_langs = None
    if (staging / CALENDAR_JSON).exists():
        try:
            new_cal = calendar_from_json((staging / CALENDAR_JSON).read_text(encoding="utf-8"))
            if new_cal.synthetic:
                raise DataError("synthetic calendar can never be published")
        except (DataError, ValueError, KeyError, TypeError) as err:
            log(f"::warning::calendar rejected, keeping the last good version ({err})")
            new_cal = None
    if (staging / LANGUAGES_JSON).exists():
        try:
            new_langs = languages_from_json((staging / LANGUAGES_JSON).read_text(encoding="utf-8"))
            if new_langs.synthetic:
                raise DataError("synthetic languages can never be published")
        except (DataError, ValueError, KeyError, TypeError) as err:
            log(f"::warning::languages rejected, keeping the last good version ({err})")
            new_langs = None

    files: dict[str, str] = {}
    if new_cal is not None:
        files[CALENDAR_JSON] = calendar_to_json(new_cal)
        files.update(calendar_files(new_cal))
    if new_langs is not None:
        files[LANGUAGES_JSON] = languages_to_json(new_langs)
        files.update(language_files(new_langs))
    for name, body in files.items():
        if name not in allowed_files():
            raise DataError(f"refusing to write {name}")
        if name.endswith(".svg"):
            problems = svg_problems(body)
            if problems:
                raise DataError(f"{name}: {problems[0]}")

    final_cal = new_cal or current_cal
    final_langs = new_langs or current_langs
    readmes = {}
    for lang, rel in READMES.items():
        original = (root / rel).read_text(encoding="utf-8")
        readmes[rel] = (original, inject(original, readme_block(lang, final_cal, final_langs)))

    # Everything is rendered and validated: now swap, file by file.
    changed: list[str] = []
    out_dir = root / DYNAMIC_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out_dir.parent, prefix=".dynamic-") as tmp:
        tmp_dir = Path(tmp)
        for name, body in sorted(files.items()):
            target = out_dir / name
            if target.exists() and target.read_text(encoding="utf-8") == body:
                continue
            staged = tmp_dir / name
            _write_text(staged, body)
            os.replace(staged, target)
            changed.append(f"{DYNAMIC_DIR.as_posix()}/{name}")
        for rel, (before, after) in readmes.items():
            if before != after:
                staged = tmp_dir / rel.name
                _write_text(staged, after)
                os.replace(staged, root / rel)
                changed.append(rel.as_posix())
    return changed


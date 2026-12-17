"""Data charts: isometric contribution calendar, flat calendar and languages.

All charts are pure functions of validated data plus a theme and language.
No clock, no randomness: the same input always gives the same bytes.
"""

from __future__ import annotations

import datetime as dt
import math

from . import content
from .data import Calendar, Languages, levels, summarize
from .svgkit import document, el, esc, num, path_d, text
from .theme import FONT_SANS, PAD, WIDTH, Theme


def fmt_date(d: dt.date, lang: str) -> str:
    months = content.CHARTS[lang]["months"]
    if lang == "en":
        return f"{months[d.month - 1]} {d.day}, {d.year}"
    return f"{d.day} {months[d.month - 1]} {d.year}"


def fmt_short(d: dt.date, lang: str) -> str:
    months = content.CHARTS[lang]["months"]
    return f"{months[d.month - 1]} {d.day}" if lang == "en" else f"{d.day} {months[d.month - 1]}"


def fmt_int(n: int, lang: str) -> str:
    s = f"{n:,}"
    return s if lang == "en" else s.replace(",", ".")


def fmt_pct(pct: float, lang: str) -> str:
    s = "<0.1%" if 0 < pct < 0.05 else f"{pct:.1f}%"
    return s if lang == "en" else s.replace(".", ",")


def _shade(hex_color: str, factor: float) -> str:
    h = hex_color.lstrip("#")
    rgb = [int(h[i : i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{max(0, min(255, round(c * factor))):02x}" for c in rgb)


def _week_and_day(cal: Calendar, d: dt.date) -> tuple[int, int]:
    offset = (d - cal.start).days
    return offset // 7, offset % 7


def _synthetic_badge(theme: Theme, lang: str, x: float, y: float) -> str:
    return text(x, y, content.CHARTS[lang]["synthetic"], fill=theme.flame, font_size=18,
                font_weight="700", letter_spacing="2", font_family=FONT_SANS)


def _month_starts(cal: Calendar) -> list[tuple[int, dt.date]]:
    """(week index, first day) for each month that starts inside the window."""
    out = []
    for day in cal.days:
        if day.date.day == 1:
            week, _ = _week_and_day(cal, day.date)
            if week < 51:  # skip a label that would sit on the last column
                out.append((week, day.date))
    return out


# ---------------------------------------------------------------- 3D calendar

# Screen vectors for one week step and one weekday step, and the bar height.
WX, WY = 18.0, 2.2
DX, DY = -14.0, 8.6
MAX_H = 112.0
INSET = 0.14


def bar_height(count: int, peak: int) -> float:
    if count <= 0 or peak <= 0:
        return 0.0
    # Square root keeps one isolated peak from flattening the rest of the year.
    return 6.0 + (MAX_H - 6.0) * math.sqrt(count / peak)


def draw_order(cal: Calendar) -> list[tuple[int, int]]:
    """Back-to-front order for the painter's algorithm.

    Both screen vectors point down, so depth grows with w*WY + d*DY. Ties are
    broken by week, then weekday, to keep the output stable.
    """
    cells = [(w, d) for w in range(52) for d in range(7)]
    return sorted(cells, key=lambda c: (c[0] * WY + c[1] * DY, c[0], c[1]))


def calendar_3d(cal: Calendar, theme: Theme, lang: str) -> str:
    labels = content.CHARTS[lang]
    lv = levels(cal)
    by_cell = {_week_and_day(cal, d.date): d for d in cal.days}
    peak = cal.max
    summary = summarize(cal)

    w_total, h_total = WIDTH, 520
    ox, oy = 150.0, 250.0

    def P(w: float, d: float, z: float = 0.0) -> tuple[float, float]:
        return (ox + w * WX + d * DX, oy + w * WY + d * DY - z)

    shapes = []
    for w, d in draw_order(cal):
        day = by_cell[(w, d)]
        level = lv[day.date]
        top_color = theme.levels[level]
        h = bar_height(day.count, peak) or 1.6
        a, b = w + INSET, w + 1 - INSET
        c0, c1 = d + INSET, d + 1 - INSET
        top = [P(a, c0, h), P(b, c0, h), P(b, c1, h), P(a, c1, h)]
        right = [P(b, c0, 0), P(b, c1, 0), P(b, c1, h), P(b, c0, h)]
        front = [P(a, c1, 0), P(b, c1, 0), P(b, c1, h), P(a, c1, h)]
        side_factor = 0.72 if theme.name == "dark" else 0.86
        front_factor = 0.56 if theme.name == "dark" else 0.74
        shapes.append(el("path", d=path_d(right, True), fill=_shade(top_color, side_factor)))
        shapes.append(el("path", d=path_d(front, True), fill=_shade(top_color, front_factor)))
        shapes.append(el("path", d=path_d(top, True), fill=top_color))

    parts = [
        text(PAD, 64, labels["calendar_title"], fill=theme.text, font_size=30, font_weight="600",
             font_family=FONT_SANS),
        text(PAD, 102, f"{fmt_date(cal.start, lang)} – {fmt_date(cal.end, lang)}", fill=theme.text_2,
             font_size=24, font_family=FONT_SANS),
        el("g", "".join(shapes)),
    ]
    if cal.synthetic:
        parts.append(_synthetic_badge(theme, lang, PAD, 26))

    # Weekday labels after the last week (right edge), where no bar can cover them.
    for d in (1, 3, 5):
        x, y = P(52, d + 0.5)
        parts.append(text(x + 12, y + 7, labels["weekdays"][d], fill=theme.text_3, font_size=19,
                          font_family=FONT_SANS))
    # Month labels along the front edge.
    for week, first in _month_starts(cal):
        x, y = P(week + 0.5, 7)
        parts.append(text(x, y + 30, labels["months"][first.month - 1], fill=theme.text_3,
                          font_size=19, text_anchor="middle", font_family=FONT_SANS))
    # Peak marker.
    if summary.busiest is not None:
        w, d = _week_and_day(cal, summary.busiest.date)
        h = bar_height(summary.busiest.count, peak)
        x, y = P(w + 0.5, d + 0.5, h)
        label = f"{labels['peak']} · {fmt_int(summary.busiest.count, lang)} · {fmt_short(summary.busiest.date, lang)}"
        anchor = "end" if x > WIDTH * 0.62 else "start"
        tx = x - 10 if anchor == "end" else x + 10
        parts.append(el("path", d=f"M{num(x)} {num(y - 4)}V{num(y - 34)}", stroke=theme.text_3,
                        stroke_width="1.6"))
        parts.append(text(tx, y - 40, label, fill=theme.text_2, font_size=20,
                          text_anchor=anchor, font_family=FONT_SANS))
    # Orientation (bottom left, clear of the ribbon) and legend (top right).
    parts.append(text(PAD, h_total - 30, f"← {labels['older']}  ·  {labels['newer']} →", fill=theme.text_3,
                      font_size=20, font_family=FONT_SANS))
    legend_y = 102
    lx = WIDTH - PAD - 5 * 26 - 70
    parts.append(text(lx - 10, legend_y, labels["less"], fill=theme.text_3, font_size=20,
                      text_anchor="end", font_family=FONT_SANS))
    for i, color in enumerate(theme.levels):
        parts.append(el("rect", x=num(lx + i * 26), y=num(legend_y - 17), width="20", height="20",
                        rx="4", fill=color))
    parts.append(text(lx + 5 * 26 + 6, legend_y, labels["more"], fill=theme.text_3, font_size=20,
                      font_family=FONT_SANS))
    return document(w_total, h_total, "".join(parts), title=labels["calendar_title"],
                    desc=summary_sentence(cal, lang))


# ---------------------------------------------------------------- 2D calendar

def calendar_2d(cal: Calendar, theme: Theme, lang: str) -> str:
    labels = content.CHARTS[lang]
    lv = levels(cal)
    cell, gap = 15.0, 4.0
    left, top = PAD + 56, 146.0
    parts = [
        text(PAD, 60, labels["calendar_title"], fill=theme.text, font_size=28, font_weight="600",
             font_family=FONT_SANS),
        text(PAD, 94, f"{fmt_date(cal.start, lang)} – {fmt_date(cal.end, lang)}", fill=theme.text_2,
             font_size=22, font_family=FONT_SANS),
    ]
    if cal.synthetic:
        parts.append(_synthetic_badge(theme, lang, PAD, 26))
    for week, first in _month_starts(cal):
        parts.append(text(left + week * (cell + gap), top - 10, labels["months"][first.month - 1],
                          fill=theme.text_3, font_size=17, font_family=FONT_SANS))
    for d in (1, 3, 5):
        parts.append(text(left - 10, top + d * (cell + gap) + 12, labels["weekdays"][d],
                          fill=theme.text_3, font_size=16, text_anchor="end", font_family=FONT_SANS))
    cells = []
    for day in cal.days:
        w, d = _week_and_day(cal, day.date)
        cells.append(el("rect", x=num(left + w * (cell + gap)), y=num(top + d * (cell + gap)),
                        width=num(cell), height=num(cell), rx="3", fill=theme.levels[lv[day.date]]))
    parts.append(el("g", "".join(cells)))
    base_y = top + 7 * (cell + gap) + 40
    lx = WIDTH - PAD - 5 * (cell + gap) - 60
    parts.append(text(lx - 10, base_y, labels["less"], fill=theme.text_3, font_size=17,
                      text_anchor="end", font_family=FONT_SANS))
    for i, color in enumerate(theme.levels):
        parts.append(el("rect", x=num(lx + i * (cell + gap)), y=num(base_y - 13), width=num(cell),
                        height=num(cell), rx="3", fill=color))
    parts.append(text(lx + 5 * (cell + gap) + 6, base_y, labels["more"], fill=theme.text_3, font_size=17,
                      font_family=FONT_SANS))
    return document(WIDTH, base_y + 30, "".join(parts), title=labels["calendar_title"],
                    desc=summary_sentence(cal, lang))


# ---------------------------------------------------------------- languages

def languages_chart(langs: Languages, theme: Theme, lang: str, top_n: int = 6) -> str:
    labels = content.CHARTS[lang]
    rows = list(langs.bytes_by_language[:top_n])
    rest = sum(b for _, b in langs.bytes_by_language[top_n:])
    other = "Other" if lang == "en" else "Outras"
    if rest:
        rows.append((other, rest))
    total = langs.total
    palette = [theme.accent, theme.amber, theme.ridge_2, theme.text_3, theme.flame, theme.text_2, theme.ridge]
    bar_x, bar_y, bar_w = PAD, 120.0, WIDTH - 2 * PAD
    parts = [
        text(PAD, 60, labels["langs_title"], fill=theme.text, font_size=28, font_weight="600",
             font_family=FONT_SANS),
        text(PAD, 94, labels["langs_note"], fill=theme.text_2, font_size=22, font_family=FONT_SANS),
    ]
    if langs.synthetic:
        parts.append(_synthetic_badge(theme, lang, PAD, 26))
    x = bar_x
    segs = []
    for i, (_, size) in enumerate(rows):
        w = bar_w * size / total
        segs.append(el("rect", x=num(x), y=num(bar_y), width=num(max(w - 2, 1)), height="18",
                       fill=palette[i % len(palette)]))
        x += w
    parts.append(el("g", "".join(segs)))
    col_w = bar_w / 2
    for i, (name, size) in enumerate(rows):
        cx = bar_x + (i % 2) * col_w
        cy = bar_y + 70 + (i // 2) * 42
        pct_s = fmt_pct(100 * size / total, lang)
        parts.append(el("rect", x=num(cx), y=num(cy - 15), width="16", height="16", rx="4",
                        fill=palette[i % len(palette)]))
        parts.append(text(cx + 28, cy, name, fill=theme.text, font_size=23, font_family=FONT_SANS))
        parts.append(text(cx + col_w - 40, cy, pct_s, fill=theme.text_2, font_size=23,
                          text_anchor="end", font_family=FONT_SANS))
    height = bar_y + 70 + ((len(rows) + 1) // 2) * 42 + 10
    desc = ", ".join(f"{n} {fmt_pct(100 * b / total, lang)}" for n, b in rows)
    return document(WIDTH, height, "".join(parts), title=labels["langs_title"], desc=desc)


# ---------------------------------------------------------------- text summary

def summary_sentence(cal: Calendar, lang: str) -> str:
    s = summarize(cal)
    start, end = fmt_date(s.start, lang), fmt_date(s.end, lang)
    if lang == "en":
        out = (f"From {start} to {end}: {fmt_int(s.total, lang)} contributions visible on the calendar, "
               f"on {s.active_days} of {len(cal.days)} days")
        if s.busiest:
            out += (f"; busiest day {fmt_date(s.busiest.date, lang)} with {fmt_int(s.busiest.count, lang)}; "
                    f"longest run of active days: {s.longest_streak}.")
        else:
            out += "."
        return out
    out = (f"De {start} a {end}: {fmt_int(s.total, lang)} contribuições visíveis no calendário, "
           f"em {s.active_days} de {len(cal.days)} dias")
    if s.busiest:
        out += (f"; dia mais ativo em {fmt_date(s.busiest.date, lang)}, com {fmt_int(s.busiest.count, lang)}; "
                f"maior sequência de dias com atividade: {s.longest_streak}.")
    else:
        out += "."
    return out

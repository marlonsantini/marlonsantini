"""Editorial art: the header and the PipocaClub feature.

Concept: a fingerprint that catches fire. Ridges nest around a core and pull
upward into a flame tip. One amber light runs along three ridges once and
leaves; the static drawing is complete without it.
"""

from __future__ import annotations

import math

from . import content
from .svgkit import document, el, esc, num, smooth_d, text
from .theme import FONT_MONO, FONT_SANS, LIGHT_DELAY, LIGHT_SECONDS, PAD, TYPE, WIDTH, Theme


def _rng(seed: int):
    """Small deterministic generator (LCG) so ridge breaks never change between runs."""
    # Mix the seed first: consecutive seeds would otherwise give nearly equal
    # first values and every ridge would break at the same spot.
    state = ((seed * 2654435761) ^ 0x9E3779B9) & 0xFFFFFFFF
    for _ in range(3):
        state = (1664525 * state + 1013904223) & 0xFFFFFFFF

    def next_float() -> float:
        nonlocal state
        state = (1664525 * state + 1013904223) & 0xFFFFFFFF
        return state / 0xFFFFFFFF

    return next_float


def _dash_pattern(seed: int) -> str:
    """Long ridges with a few short gaps, like breaks in a real fingerprint."""
    rand = _rng(seed)
    parts: list[float] = []
    total = 0.0
    while total < 100:
        dash = 18 + rand() * 34
        gap = 1.2 + rand() * 2.6
        parts += [dash, gap]
        total += dash + gap
    return " ".join(num(p) for p in parts)


def _ridge_points(k: float, cx: float, tip_y: float, core_y: float, base_y: float, half_w: float):
    """One closed ridge loop. k=1 is the outermost ridge, small k is near the core."""
    top = core_y - (core_y - tip_y) * (k ** 0.55)
    bottom = core_y + (base_y - core_y) * k
    width = half_w * k
    pts = []
    steps = 44
    for i in range(steps):
        t = 2 * math.pi * i / steps
        u = math.sin(t / 2)  # 0 at the tip, 1 at the bottom
        y = top + (bottom - top) * (1 - math.cos(t)) / 2
        wobble = 1 + 0.035 * math.sin(3 * t + k * 7)
        x = width * math.sin(t) * (u ** 0.75) * wobble
        # The flame leans slightly to the right toward the tip.
        rise = max(0.0, (base_y - y) / (base_y - tip_y))
        x += 26 * rise ** 2.4
        pts.append((cx + x, y))
    return pts


def fingerprint_flame(theme: Theme, cx: float, tip_y: float, base_y: float, half_w: float,
                      with_light: bool = True) -> str:
    core_y = tip_y + (base_y - tip_y) * 0.62
    ridges = 15
    shapes: list[str] = []
    lights: list[str] = []
    light_ridges = {5: 0.0, 8: 0.32, 11: 0.64}
    for i in range(ridges):
        k = 1 - i / ridges * 0.9  # 1.0 → 0.1
        pts = _ridge_points(k, cx, tip_y, core_y, base_y, half_w)
        d = smooth_d(pts)
        if i >= ridges - 2:
            color, width = theme.accent, 4
        elif i >= ridges - 6:
            color, width = theme.ridge_2, 3.2
        else:
            color, width = theme.ridge, 3
        shapes.append(
            el(
                "path",
                d=d,
                fill="none",
                stroke=color,
                stroke_width=num(width),
                stroke_linecap="round",
                pathLength="100",
                stroke_dasharray=_dash_pattern(101 + i),
            )
        )
        if with_light and i in light_ridges:
            delay = LIGHT_DELAY + light_ridges[i]
            lights.append(
                el(
                    "path",
                    d=d,
                    fill="none",
                    stroke=theme.amber,
                    stroke_width="5",
                    stroke_linecap="round",
                    pathLength="100",
                    class_="lt",
                    style=f"animation-delay:{num(delay)}s",
                )
            )
    # Open arches under the loops, as in a real fingerprint.
    arches = []
    for j in range(5):
        y = base_y + 12 + j * 12
        w = half_w * (1.0 + j * 0.1)
        d = (
            f"M{num(cx - w)} {num(y + 18 + j * 3)}"
            f"Q{num(cx + 6)} {num(y - 26)} {num(cx + w)} {num(y + 15 + j * 3)}"
        )
        arches.append(
            el(
                "path",
                d=d,
                fill="none",
                stroke=theme.ridge,
                stroke_width="3",
                stroke_linecap="round",
                pathLength="100",
                stroke_dasharray=_dash_pattern(301 + j),
            )
        )
    drawing = el("g", "".join(arches + shapes))
    return drawing + el("g", "".join(lights)) if lights else drawing


LIGHT_STYLE = (
    ".lt{stroke-dasharray:14 186;stroke-dashoffset:14;"
    f"animation:run {num(LIGHT_SECONDS)}s cubic-bezier(.2,.7,.2,1) 0s 1 both}}"
    "@keyframes run{from{stroke-dashoffset:14}to{stroke-dashoffset:-100}}"
    "@media (prefers-reduced-motion:reduce){.lt{animation:none}}"
)


# Smallest type allowed in the editorial art. GitHub scales images to the
# README column: about 294 px wide on a 360 px phone, so 58 units ≈ 14 px.
MIN_TYPE = 58
# The next-episode figure is no larger than the header name once the art is capped at 640 px on desktop:
# 168 / 1200 x 640 = 89.6 px, while the name renders at about 90 px in the 846 px column.
EPISODE_TYPE = 168


def header(theme: Theme, animated: bool = True) -> str:
    """Name and the fingerprint flame. Role and stack live in the README text.

    The static variant is the same drawing without the travelling light; the
    README serves it to readers who ask the system for reduced motion.
    """
    w, h = WIDTH, 340
    left = PAD + 8
    first, last = content.NAME.split(" ", 1)
    flame = fingerprint_flame(theme, cx=900, tip_y=22, base_y=236, half_w=140, with_light=animated)
    body = [
        flame,
        text(left, 150, first, fill=theme.text, font_size=128, font_weight="700",
             letter_spacing="-3", font_family=FONT_SANS),
        text(left, 272, last, fill=theme.text, font_size=128, font_weight="700",
             letter_spacing="-3", font_family=FONT_SANS),
        el("rect", x=num(left + 4), y="300", width="72", height="8", rx="4", fill=theme.accent),
    ]
    return document(
        w, h, "".join(body),
        title=content.HEADER["title"],
        desc=content.HEADER["desc"],
        style=LIGHT_STYLE if animated else None,
    )


def feature(theme: Theme, lang: str) -> str:
    """PipocaClub answers one question: which episode is next."""
    c = content.FEATURE[lang]
    w, h = WIDTH, 380
    left = PAD + 8
    right = WIDTH - PAD - 8
    col = 660
    parts = [
        text(left, 96, c["kicker"], fill=theme.accent_text, font_size=MIN_TYPE, font_weight="700",
             letter_spacing="3", font_family=FONT_SANS),
        text(left - 6, 334, c["episode"], fill=theme.text, font_size=EPISODE_TYPE, font_weight="700",
             letter_spacing="-5", font_family=FONT_SANS),
    ]
    total, watched = 10, 5
    gap = 10
    seg = (right - col - gap * (total - 1)) / total
    on_accent = theme.page if theme.name == "dark" else "#ffffff"
    top, seg_h = 196, 64
    for i in range(total):
        x = col + i * (seg + gap)
        if i < watched:
            parts.append(el("rect", x=num(x), y=num(top), width=num(seg), height=num(seg_h), rx="8",
                            fill=theme.accent))
            cx, cy = x + seg / 2, top + seg_h / 2
            parts.append(el("path", d=f"M{num(cx - 9)} {num(cy + 1)}l6 6 12-13", fill="none",
                            stroke=on_accent, stroke_width="4", stroke_linecap="round",
                            stroke_linejoin="round"))
        elif i == watched:
            parts.append(el("rect", x=num(x + 2.5), y=num(top - 18), width=num(seg - 5),
                            height=num(seg_h + 36), rx="9", fill="none", stroke=theme.accent,
                            stroke_width="5"))
        else:
            parts.append(el("rect", x=num(x + 1.5), y=num(top + 1.5), width=num(seg - 3),
                            height=num(seg_h - 3), rx="7", fill="none", stroke=theme.ridge_2,
                            stroke_width="3"))
    parts.append(text(col, 334, c["progress"], fill=theme.text_2, font_size=MIN_TYPE,
                      font_family=FONT_SANS))
    return document(w, h, "".join(parts), title=c["alt"])

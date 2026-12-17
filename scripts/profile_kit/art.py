"""Editorial art: header, PipocaClub feature and the Views → Compose card.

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


def fingerprint_flame(theme: Theme, cx: float, tip_y: float, base_y: float, half_w: float) -> str:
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
        if i in light_ridges:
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
    return el("g", "".join(arches + shapes)) + el("g", "".join(lights))


LIGHT_STYLE = (
    ".lt{stroke-dasharray:14 186;stroke-dashoffset:14;"
    f"animation:run {num(LIGHT_SECONDS)}s cubic-bezier(.2,.7,.2,1) 0s 1 both}}"
    "@keyframes run{from{stroke-dashoffset:14}to{stroke-dashoffset:-100}}"
    "@media (prefers-reduced-motion:reduce){.lt{animation:none}}"
)


def header(theme: Theme) -> str:
    w, h = WIDTH, 400
    left = PAD + 8
    body = [
        fingerprint_flame(theme, cx=940, tip_y=30, base_y=300, half_w=150),
        text(left, 176, content.NAME, fill=theme.text, font_size=TYPE["display"] - 8,
             font_weight="700", letter_spacing="-2", font_family=FONT_SANS),
        text(left, 240, content.ROLE, fill=theme.text, font_size=TYPE["lead"],
             font_weight="600", font_family=FONT_SANS),
        text(left, 292, " · ".join(content.STACK), fill=theme.text_2, font_size=27,
             font_family=FONT_SANS),
        el("rect", x=num(left), y="324", width="64", height="5", rx="2.5", fill=theme.accent),
    ]
    return document(
        w, h, "".join(body),
        title=f"{content.NAME}, {content.ROLE}",
        desc=" · ".join(content.STACK),
        style=LIGHT_STYLE,
    )


def feature(theme: Theme, lang: str) -> str:
    c = content.FEATURE[lang]
    w, h = WIDTH, 560
    left = PAD + 8
    tile_w, gap, tile_h, tile_y = 92, 14.4, 120, 330
    parts = [
        text(left, 92, c["kicker"], fill=theme.accent_text, font_size=22, font_weight="700",
             letter_spacing="4", font_family=FONT_SANS),
        text(left, 190, c["question"], fill=theme.text, font_size=76, font_weight="700",
             letter_spacing="-1.5", font_family=FONT_SANS),
        text(left, 296, c["season"], fill=theme.text_2, font_size=28, font_family=FONT_SANS),
    ]
    watched, nxt = 5, 6
    on_accent = theme.page if theme.name == "dark" else "#ffffff"
    for i in range(10):
        ep = i + 1
        x = left + i * (tile_w + gap)
        label = f"E{ep}"
        if ep <= watched:
            parts.append(el("rect", x=num(x), y=num(tile_y), width=num(tile_w), height=num(tile_h),
                            rx="14", fill=theme.accent))
            parts.append(text(x + tile_w / 2, tile_y + 58, label, fill=on_accent, font_size=32,
                              font_weight="700", text_anchor="middle", font_family=FONT_SANS))
            # check mark
            cx, cy = x + tile_w / 2, tile_y + 88
            parts.append(el("path", d=f"M{num(cx - 11)} {num(cy)}l8 8 15-16", fill="none",
                            stroke=on_accent, stroke_width="4", stroke_linecap="round",
                            stroke_linejoin="round"))
        elif ep == nxt:
            parts.append(el("rect", x=num(x + 2), y=num(tile_y + 2), width=num(tile_w - 4),
                            height=num(tile_h - 4), rx="13", fill="none", stroke=theme.accent,
                            stroke_width="4"))
            parts.append(text(x + tile_w / 2, tile_y + 72, label, fill=theme.text, font_size=34,
                              font_weight="700", text_anchor="middle", font_family=FONT_SANS))
            parts.append(text(x + tile_w / 2, 296, c["next"], fill=theme.accent_text, font_size=26,
                              font_weight="600", text_anchor="middle", font_family=FONT_SANS))
            parts.append(el("path", d=f"M{num(x + tile_w / 2)} 306v14", stroke=theme.accent,
                            stroke_width="3", stroke_linecap="round"))
        else:
            parts.append(el("rect", x=num(x + 1.5), y=num(tile_y + 1.5), width=num(tile_w - 3),
                            height=num(tile_h - 3), rx="13.5", fill="none", stroke=theme.ridge_2,
                            stroke_width="3"))
            parts.append(text(x + tile_w / 2, tile_y + 72, label, fill=theme.text_3, font_size=32,
                              font_weight="600", text_anchor="middle", font_family=FONT_SANS))
    track_w = 10 * tile_w + 9 * gap
    parts.append(el("rect", x=num(left), y="482", width=num(track_w), height="8", rx="4", fill=theme.line))
    parts.append(el("rect", x=num(left), y="482", width=num(5 * (tile_w + gap) - gap / 2), height="8",
                    rx="4", fill=theme.accent))
    parts.append(text(left, 534, c["seen"], fill=theme.text_2, font_size=26, font_family=FONT_SANS))
    return document(w, h, "".join(parts), title=c["alt"])


def compare(theme: Theme, lang: str) -> str:
    c = content.COMPARE
    lc = c[lang]
    w, h = WIDTH, 500
    card_w, card_h, top = 520, 316, 24
    xs = (PAD, WIDTH - PAD - card_w)
    parts = []
    for side, x in zip(("left", "right"), xs):
        data = c[side]
        is_new = side == "right"
        parts.append(el("rect", x=num(x + 1.5), y=num(top + 1.5), width=num(card_w - 3),
                        height=num(card_h - 3), rx="18", fill="none",
                        stroke=theme.accent if is_new else theme.ridge_2, stroke_width="3"))
        parts.append(text(x + 36, top + 76, data["repo"], fill=theme.text, font_size=46,
                          font_weight="700", letter_spacing="-0.5", font_family=FONT_SANS))
        parts.append(text(x + 36, top + 120, lc["right_tag" if is_new else "left_tag"],
                          fill=theme.accent_text if is_new else theme.text_3, font_size=27,
                          font_weight="600", font_family=FONT_SANS))
        for j, item in enumerate(data["items"]):
            parts.append(text(x + 36, top + 186 + j * 44, item, fill=theme.text_2, font_size=25,
                              font_family=FONT_MONO))
    mid = WIDTH / 2
    parts.append(el("path", d=f"M{num(mid - 20)} {num(top + card_h / 2)}h34m-12 -12 12 12-12 12",
                    fill="none", stroke=theme.accent, stroke_width="4", stroke_linecap="round",
                    stroke_linejoin="round"))
    # Shared foundation row
    y = top + card_h + 70
    parts.append(text(PAD + 4, y + 10, lc["shared"], fill=theme.text_3, font_size=26,
                      font_family=FONT_SANS))
    x = PAD + 150
    for chip in c["shared"]:
        cw = 26 + len(chip) * 14.6
        parts.append(el("rect", x=num(x), y=num(y - 28), width=num(cw), height="52", rx="10",
                        fill="none", stroke=theme.ridge_2, stroke_width="2"))
        parts.append(text(x + 13, y + 7, chip, fill=theme.text_2, font_size=24, font_family=FONT_MONO))
        x += cw + 16
    return document(w, h, "".join(parts), title=lc["alt"])

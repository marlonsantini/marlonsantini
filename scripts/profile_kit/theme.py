"""Design tokens for every generated SVG.

The palette comes from public FingerFire references (fingerfire.com.br):
the favicon ridges (#e3242b red, #f65d22 orange, #fda520 amber) and the
site's near-black background (#0d1017). Graphite and soft white come from the
site's neutral scale (oklch hue 265), converted to sRGB and rounded.

Orange is an accent, never a fill for large areas. Each theme is tuned for the
GitHub page background it sits on (dark #0d1117, light #ffffff); SVGs keep a
transparent background so they blend with the page.
"""

from __future__ import annotations

from dataclasses import dataclass

FONT_SANS = (
    "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', "
    "'Helvetica Neue', Arial, sans-serif"
)
FONT_MONO = (
    "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, "
    "'Liberation Mono', monospace"
)


@dataclass(frozen=True)
class Theme:
    name: str
    page: str          # GitHub page background, used only for contrast checks
    text: str          # soft white / graphite
    text_2: str        # secondary text
    text_3: str        # captions
    ridge: str         # fingerprint ridges, quiet
    ridge_2: str       # ridges closer to the core
    line: str          # hairlines, empty cells
    flame: str         # brand red, small doses
    accent: str        # brand orange, graphics and large type
    accent_text: str   # orange tuned for small text on this background
    amber: str         # the light that travels once
    levels: tuple[str, str, str, str, str]  # contribution levels 0..4


DARK = Theme(
    name="dark",
    page="#0d1117",
    text="#eef0f4",
    text_2="#b4bac6",
    text_3="#8b93a1",
    ridge="#2f3542",
    ridge_2="#4a5262",
    line="#252b36",
    flame="#e3242b",
    accent="#f65d22",
    accent_text="#ff8a4c",
    amber="#fda520",
    levels=("#1b2029", "#5a2a1c", "#a3401b", "#e2581f", "#fda520"),
)

LIGHT = Theme(
    name="light",
    page="#ffffff",
    text="#171b22",
    text_2="#4b5363",
    text_3="#5f6776",
    ridge="#d9dce2",
    ridge_2="#b7bcc6",
    line="#e6e8ec",
    flame="#c81e25",
    accent="#e4541c",
    accent_text="#b23d0c",
    amber="#d98400",
    levels=("#eceef1", "#fdd6bf", "#f9a06d", "#e4541c", "#a8310a"),
)

THEMES = (DARK, LIGHT)

# Canvas widths. GitHub scales images to the README column (about 830 px on a
# 1440 px desktop and about 330 px on a 390 px phone), so type sizes below are
# chosen to stay readable at roughly 0.28x.
WIDTH = 1200
PAD = 48          # outer margin for accents, descenders and glow
RADIUS = 18

TYPE = {
    "display": 92,   # name in the header
    "title": 64,
    "lead": 40,
    "label": 30,
    "caption": 24,
    "micro": 20,
}

# Animation: one pass of light, no loop, no flashes.
LIGHT_SECONDS = 2.6
LIGHT_DELAY = 0.4


def relative_luminance(hex_color: str) -> float:
    hex_color = hex_color.lstrip("#")
    channels = [int(hex_color[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a: str, b: str) -> float:
    la, lb = relative_luminance(a), relative_luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

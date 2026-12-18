"""Editorial art for the FingerFire header and PipocaClub."""

from __future__ import annotations

from . import content
from .svgkit import document, el, num, text
from .theme import FONT_MONO, FONT_SANS, PAD, TYPE, WIDTH, Theme


# Drawn in a 288-unit square. Each group follows a separate fingerprint arch.
RIDGES = (
    # Main tip
    "M67 128 C48 78 127 19 177 7 Q171 17 176 23",
    "M78 149 C46 97 100 48 151 23 Q167 14 167 23 L176 31",
    "M78 126 C61 88 133 39 152 31 Q159 27 164 33 L175 40",
    "M85 116 Q78 86 143 44 Q161 30 171 51",
    "M93 103 C105 78 159 42 161 52 Q161 56 152 60 L124 76",
    "M94 120 Q111 87 173 56",
    # Long whorl sweeping left
    "M79 180 C81 122 114 97 179 63",
    "M86 177 C94 115 138 99 182 70",
    "M94 171 Q105 122 161 92 Q168 88 172 100 L181 123 Q189 142 197 128",
    "M102 173 Q115 126 152 108 Q162 100 166 114 Q178 153 199 140 Q206 135 203 127",
    "M110 166 Q121 135 152 118 Q158 115 163 132",
    "M130 141 Q141 127 149 131",
    # Right fork
    "M177 86 Q200 72 194 56 Q210 85 219 90",
    "M183 92 L198 80 Q205 95 230 105",
    "M188 99 Q193 88 203 97 L228 112",
    "M191 113 Q188 101 200 106 Q227 114 249 140",
    "M201 114 Q270 139 277 189",
    "M193 128 Q190 117 203 123 Q255 146 265 180 Q278 218 243 244",
    "M211 134 C258 159 286 231 195 260",
    "M213 145 C262 171 264 238 197 251",
    "M211 153 C250 175 250 228 223 235",
    "M216 166 Q249 199 224 224",
    "M218 181 Q235 203 223 213",
    # Left fork
    "M46 131 Q51 153 72 157",
    "M39 137 Q49 164 71 165",
    "M32 142 Q44 172 70 174",
    "M25 149 Q38 181 75 184",
    "M12 215 Q-2 181 19 158 L32 175",
    "M19 209 Q8 191 20 172 L28 180",
    "M27 194 Q23 183 37 188",
    "M17 225 Q39 267 105 271",
    "M26 224 C8 204 31 178 56 188 L84 201 Q85 241 122 264",
    "M86 254 Q15 236 37 198 Q41 190 52 196 L77 207 Q78 236 103 258",
    "M81 244 Q35 233 44 207 Q46 199 54 203 L70 212 Q71 230 81 244",
    "M65 232 Q48 226 53 211 L63 217 L64 223",
    # Asymmetric centre
    "M78 187 Q105 192 116 169 Q130 123 184 154 Q194 162 208 147",
    "M87 195 Q115 193 124 169 C134 135 190 158 171 169 Q164 173 148 166",
    "M99 202 Q127 199 132 166 C137 151 155 154 165 162",
    "M104 210 Q143 204 140 167",
    "M111 218 Q154 212 148 174 Q179 187 188 165",
    "M116 226 Q159 220 157 182 Q178 187 195 176 L209 182",
    "M123 233 Q161 225 165 192 Q182 194 193 186 L211 194",
    "M139 236 Q167 227 172 201 Q186 201 193 196 Q225 205 204 233",
    "M157 237 Q182 223 180 210 C209 192 210 236 172 240",
    "M172 231 Q183 225 187 214 Q200 211 187 226",
    "M92 204 Q109 264 190 245 Q221 236 217 203",
    "M100 235 Q134 270 203 249",
    "M127 261 Q169 278 219 255",
    "M117 270 Q221 298 272 218 L278 198",
    "M130 279 Q227 299 268 236",
)


LIGHT_STYLE = (
    ".fire{transform-box:fill-box;transform-origin:50% 95%;animation:sway 4s ease-in-out infinite}"
    ".lt{stroke-dasharray:24 116;animation:flow 4s linear infinite}"
    "@keyframes sway{0%,100%{transform:none}30%{transform:skewX(-2deg) scaleY(.965)}"
    "65%{transform:skewX(1.8deg) scaleY(1.015)}}"
    "@keyframes flow{0%{stroke-dashoffset:25;opacity:0}20%,65%{opacity:.9}"
    "100%{stroke-dashoffset:-115;opacity:0}}"
    "@media (prefers-reduced-motion:reduce){.lt,.fire{animation:none}.lt{opacity:0}}"
)


def fingerprint_flame(theme: Theme, with_light: bool = True) -> str:
    """Red perimeter, orange shoulders and a golden fingerprint core."""
    dark = theme.name == "dark"
    colors = ("#fff18c", "#ffcb32", "#ff691f", "#ed3020", "#db2020") if dark else (
        "#dc7500", "#e36400", "#ec4813", "#cf2215", "#ad1319")
    stops = "".join(el("stop", offset=k, stop_color=color)
                    for k, color in zip(("0", ".32", ".58", ".79", "1"), colors))
    gradient = el("radialGradient", stops, id="heat", gradientUnits="userSpaceOnUse",
                  cx=151, cy=195, r=135, gradientTransform="translate(0 34) scale(1 .8)")
    lines = "".join(el("path", d=d) for d in RIDGES)
    if with_light:
        for i, d in enumerate(RIDGES):
            if i % 3 == 1:
                continue
            delay = -((i * 31) % 40) / 10
            lines += el("path", d=d, class_="lt", pathLength="100",
                        stroke="#ffe28b" if dark else "#ffac19",
                        style=f"animation-delay:{delay}s")
    drawing = el("g", lines, class_="fire", fill="none", stroke="url(#heat)",
                 stroke_width="4.5", stroke_linecap="round", stroke_linejoin="round")
    return el("defs", gradient) + el("g", drawing, transform="translate(745 14) scale(1.1)")


# Smallest type allowed in the editorial art. GitHub scales images to the
# README column: about 294 px wide on a 360 px phone, so 58 units ≈ 14 px.
MIN_TYPE = 58
# The next-episode figure is no larger than the header name once the art is capped at 640 px on desktop:
# 168 / 1200 x 640 = 89.6 px, while the name renders at about 90 px in the 846 px column.
EPISODE_TYPE = 168


def header(theme: Theme, animated: bool = True) -> str:
    """Name and the fingerprint flame. Role and stack live in the README text.

    The static variant is the same drawing without travelling light; the
    README serves it to readers who ask the system for reduced motion.
    """
    w, h = WIDTH, 340
    left = PAD + 8
    first, last = content.NAME.split(" ", 1)
    flame = fingerprint_flame(theme, with_light=animated)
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

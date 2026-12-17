"""Tiny, dependency-free SVG writer.

Every string that reaches the document goes through `esc`. Numbers go through
`num`, which rounds to two decimals so output is byte-stable across platforms.
"""

from __future__ import annotations

from xml.sax.saxutils import escape as _escape

_ATTR_ENTITIES = {'"': "&quot;", "'": "&apos;"}


def esc(text: str) -> str:
    """Escape text for element content and attribute values."""
    return _escape(str(text), _ATTR_ENTITIES)


def num(value: float) -> str:
    rounded = round(float(value), 2)
    if rounded == int(rounded):
        return str(int(rounded))
    return f"{rounded:.2f}".rstrip("0").rstrip(".")


def attrs(**kwargs: object) -> str:
    parts = []
    for key, value in kwargs.items():
        if value is None:
            continue
        name = key.rstrip("_").replace("_", "-")
        if isinstance(value, float):
            value = num(value)
        parts.append(f'{name}="{esc(value)}"')
    return " ".join(parts)


def el(tag: str, content: str | None = None, **kwargs: object) -> str:
    a = attrs(**kwargs)
    head = f"<{tag} {a}" if a else f"<{tag}"
    if content is None:
        return head + "/>"
    return f"{head}>{content}</{tag}>"


def text(x: float, y: float, content: str, **kwargs: object) -> str:
    return el("text", esc(content), x=num(x), y=num(y), **kwargs)


def path_d(points: list[tuple[float, float]], close: bool = False) -> str:
    if not points:
        return ""
    head = f"M{num(points[0][0])} {num(points[0][1])}"
    body = "".join(f"L{num(x)} {num(y)}" for x, y in points[1:])
    return head + body + ("Z" if close else "")


def smooth_d(points: list[tuple[float, float]], closed: bool = True) -> str:
    """Catmull-Rom spline through points, written as cubic Beziers."""
    n = len(points)
    if n < 3:
        return path_d(points, close=closed)
    pts = points
    out = [f"M{num(pts[0][0])} {num(pts[0][1])}"]
    count = n if closed else n - 1
    for i in range(count):
        p0 = pts[(i - 1) % n] if closed or i > 0 else pts[0]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed or i + 2 < n else pts[-1]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        out.append(
            f"C{num(c1[0])} {num(c1[1])} {num(c2[0])} {num(c2[1])} {num(p2[0])} {num(p2[1])}"
        )
    if closed:
        out.append("Z")
    return "".join(out)


def document(
    width: float,
    height: float,
    body: str,
    *,
    title: str,
    desc: str | None = None,
    decorative: bool = False,
    style: str | None = None,
) -> str:
    """Wrap body in a standalone SVG with an accessible name.

    Decorative art gets aria-hidden; everything else gets role=img, <title>
    and, when useful, <desc>.
    """
    head_attrs = attrs(
        xmlns="http://www.w3.org/2000/svg",
        width=num(width),
        height=num(height),
        viewBox=f"0 0 {num(width)} {num(height)}",
        role=None if decorative else "img",
        aria_hidden="true" if decorative else None,
        aria_labelledby=None if decorative else ("t d" if desc else "t"),
    )
    parts = [f"<svg {head_attrs}>"]
    if not decorative:
        parts.append(el("title", esc(title), id="t"))
        if desc:
            parts.append(el("desc", esc(desc), id="d"))
    if style:
        parts.append(f"<style>{style}</style>")
    parts.append(body)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"

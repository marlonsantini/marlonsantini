"""Checks for generated SVGs and for the two README files."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

SVG_NS = "{http://www.w3.org/2000/svg}"
GENERIC_FAMILIES = ("sans-serif", "serif", "monospace", "system-ui")
FORBIDDEN_TAGS = {"script", "foreignObject", "image", "iframe", "object", "embed", "use", "a"}


def svg_problems(svg: str) -> list[str]:
    """Return a list of problems; empty means the SVG is safe to publish."""
    problems: list[str] = []
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as err:
        return [f"XML does not parse: {err}"]
    if root.tag != SVG_NS + "svg":
        problems.append("root element is not <svg>")
    vb = root.get("viewBox", "")
    parts = vb.split()
    if len(parts) != 4:
        problems.append("missing viewBox")
    else:
        try:
            if float(root.get("width", "0")) != float(parts[2]) or float(root.get("height", "0")) != float(parts[3]):
                problems.append("width/height do not match viewBox")
            if float(parts[2]) <= 0 or float(parts[3]) <= 0:
                problems.append("empty viewBox")
        except ValueError:
            problems.append("non-numeric dimensions")
    decorative = root.get("aria-hidden") == "true"
    if not decorative:
        title = root.find(SVG_NS + "title")
        if title is None or not (title.text or "").strip():
            problems.append("missing <title> for a non-decorative image")
    for node in root.iter():
        tag = node.tag.replace(SVG_NS, "")
        if tag in FORBIDDEN_TAGS:
            problems.append(f"forbidden element <{tag}>")
        for key, value in node.attrib.items():
            local = key.split("}")[-1]
            if local.lower().startswith("on"):
                problems.append(f"event handler attribute {local}")
            if local == "href" and not value.startswith("#"):
                problems.append("external reference in href")
            if "url(" in value and not re.search(r"url\(#", value):
                problems.append("external url() in attribute")
            if local == "font-family":
                last = value.split(",")[-1].strip().strip("'\"")
                if last not in GENERIC_FAMILIES:
                    problems.append(f"font stack without generic fallback: {value}")
        if tag == "style":
            css = node.text or ""
            if "@import" in css or re.search(r"url\((?!#)", css) or "@font-face" in css:
                problems.append("external resource in <style>")
            if "infinite" in css:
                from .art import LIGHT_STYLE
                if css != LIGHT_STYLE:
                    problems.append("unexpected looping animation")
            if "animation" in css and "prefers-reduced-motion" not in css:
                problems.append("animation without reduced-motion fallback")
    if "javascript:" in svg.lower():
        problems.append("javascript: URL")
    return problems


# ---------------------------------------------------------------- README

class _Collector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.imgs: list[dict] = []
        self.sources: list[dict] = []
        self.links: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "img":
            self.imgs.append(a)
        elif tag == "source":
            self.sources.append(a)
        elif tag == "a" and "href" in a:
            self.links.append(a["href"])


MD_LINK = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)")
MD_IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")


def readme_facts(md: str) -> dict:
    parser = _Collector()
    parser.feed(md)
    links = [u for _, u in MD_LINK.findall(md)] + parser.links
    images = [a.get("src", "") for a in parser.imgs] + [u for _, u in MD_IMAGE.findall(md)]
    images += [s.get("srcset", "") for s in parser.sources]
    headings = [line for line in md.splitlines() if re.match(r"#{1,6} ", line)]
    return {
        "links": links,
        "images": images,
        "img_tags": parser.imgs,
        "headings": headings,
    }


def readme_problems(md: str, root: Path) -> list[str]:
    problems: list[str] = []
    facts = readme_facts(md)
    for img in facts["img_tags"]:
        if "alt" not in img:
            problems.append(f"<img> without alt: {img.get('src')}")
    for src in facts["images"]:
        if src.startswith(("http://", "https://", "//")):
            problems.append(f"remote image: {src}")
        elif src and not (root / src).exists():
            problems.append(f"missing image: {src}")
    for href in facts["links"]:
        if href.startswith(("http://", "javascript:", "data:")):
            problems.append(f"unsafe link: {href}")
        elif not href.startswith(("https://", "#", "mailto:")):
            target = href.split("#")[0]
            if target and not (root / target).exists():
                problems.append(f"broken relative link: {href}")
        if href.startswith("mailto:"):
            problems.append("personal e-mail link in README")
    return problems


def _shape(urls: list[str]) -> list[str]:
    """Normalize language-specific URLs so EN and PT-BR can be compared."""
    out = []
    for u in urls:
        u = u.replace("README.pt-BR.md", "README.md")
        u = re.sub(r"-(en|pt-BR)\.svg$", ".svg", u)
        u = u.replace("fingerfire.com.br/en/projects/", "fingerfire.com.br/projetos/")
        u = u.replace("fingerfire.com.br/en/marlon", "fingerfire.com.br/marlon")
        u = u.replace("marlon-santini-resume.pdf", "marlon-santini-curriculo.pdf")
        out.append(u)
    return out


def parity_problems(en: str, pt: str) -> list[str]:
    a, b = readme_facts(en), readme_facts(pt)
    problems = []
    if len(a["headings"]) != len(b["headings"]):
        problems.append(f"heading count differs: en {len(a['headings'])} vs pt-BR {len(b['headings'])}")
    if sorted(_shape(a["images"])) != sorted(_shape(b["images"])):
        problems.append("images differ between languages")
    la = sorted(u for u in _shape(a["links"]) if "README" not in u)
    lb = sorted(u for u in _shape(b["links"]) if "README" not in u)
    if la != lb:
        missing = sorted(set(la) ^ set(lb))
        problems.append("links differ between languages: " + ", ".join(missing[:6]))
    if "README.pt-BR.md" not in en:
        problems.append("English README does not link to Portuguese")
    if "README.md" not in pt:
        problems.append("Portuguese README does not link to English")
    alts_en = [i.get("alt", "") for i in a["img_tags"]]
    alts_pt = [i.get("alt", "") for i in b["img_tags"]]
    for x, y in zip(alts_en, alts_pt):
        if x and x == y and len(x) > 20:
            problems.append(f"alt text not localized: {x[:40]}")
    return problems

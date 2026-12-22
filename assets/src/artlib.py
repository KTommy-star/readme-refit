"""Small illustration toolkit for the Survey Repo Builder README art.

Everything is hand-composed as SVG geometry.  Typography is converted to
outlined paths (Fraunces + Inter, both SIL OFL) so the exported files have no
font dependency and zero live <text> nodes.
"""
from __future__ import annotations

import math
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

NAVY = "#172444"
PAPER = "#FFF8E8"

LIGHT = {
    "name": "light",
    "ink": "#17343C", "detail": "#17343C",
    "card": "#FFF9EF", "card_deep": "#FBEFD9", "edge": "#17343C",
    "paper": "#FFFCF5", "paper2": "#F7E9D2",
    "olive": "#3F7D6A", "olive_deep": "#2F6555", "sage": "#A7C8B4",
    "saffron": "#EFB35C", "ochre": "#C4873F", "coral": "#E8754F", "fur": "#E8754F", "fur_dark": "#C65D3E",
    "peach": "#F6C3AE", "periwinkle": "#A9C2D6", "periwinkle_deep": "#7F9FB8",
    "butter": "#F6DFA8", "slate": "#66747A", "slate_soft": "#B7C2C2",
    "card_shadow": "#E7DCC8", "gold": "#C18535", "muted": "#665F55", "kicker": "#B05D3B",
    "mint": "#BEDCCD", "glass": "#FFFFFF", "cream": "#FFF3DF", "teal": "#17343C",
}

DARK = {
    "name": "dark",
    "ink": "#F2E7D4", "detail": "#17343C",
    "card": "#13252B", "card_deep": "#1C333A", "edge": "#F2E7D4",
    "paper": "#F6EBD6", "paper2": "#EAD9BE",
    "olive": "#76B79F", "olive_deep": "#4C9880", "sage": "#8CBBA5",
    "saffron": "#F2C576", "ochre": "#E0A857", "coral": "#F28C68", "fur": "#F28C68", "fur_dark": "#D96F4C",
    "peach": "#E9AD9A", "periwinkle": "#9FBBD2", "periwinkle_deep": "#7399B5",
    "butter": "#EED18F", "slate": "#A6B4B8", "slate_soft": "#41565C",
    "card_shadow": "#081015", "gold": "#F2C576", "muted": "#B8AF9F", "kicker": "#F2C576",
    "mint": "#79B9A2", "glass": "#FFFFFF", "cream": "#F6EBD6", "teal": "#13252B",
}

PALETTES = {"light": LIGHT, "dark": DARK}


def n(v: float) -> str:
    """Compact number formatting for path coordinates."""
    if abs(v - round(v)) < 1e-6:
        return str(int(round(v)))
    return ("%.2f" % v).rstrip("0").rstrip(".")


class Outliner:
    """Convert text to a single outlined SVG path with optional tracking."""

    def __init__(self, font_path: str | Path, wght: float | None = None, opsz: float | None = None):
        font = TTFont(str(font_path))
        axes = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in font["fvar"].axes} if "fvar" in font else {}
        loc = {}
        if "wght" in axes and wght is not None:
            loc["wght"] = max(axes["wght"][0], min(axes["wght"][2], wght))
        if "opsz" in axes and opsz is not None:
            loc["opsz"] = max(axes["opsz"][0], min(axes["opsz"][2], opsz))
        if loc:
            font = instantiateVariableFont(font, loc, inplace=False)
        self.font = font
        self.gs = font.getGlyphSet()
        self.cmap = font.getBestCmap()
        self.upem = font["head"].unitsPerEm
        self.hmtx = font["hmtx"]

    def _layout(self, text: str, size: float, x: float, y: float, tracking: float, anchor: str):
        scale = size / self.upem
        glyph_names = []
        advances = []
        for ch in text:
            gname = self.cmap.get(ord(ch))
            if gname is None:
                gname = self.cmap.get(ord("?"))
            glyph_names.append(gname)
            advances.append(self.hmtx.metrics[gname][0] * scale)
        track = tracking * size
        total = sum(advances) + track * max(0, len(text) - 1)
        if anchor == "middle":
            x -= total / 2
        elif anchor == "end":
            x -= total
        return x, glyph_names, advances, total, track

    def width(self, text: str, size: float, tracking: float = 0.0) -> float:
        _, _, _, total, _ = self._layout(text, size, 0, 0, tracking, "start")
        return total

    def path(self, text: str, size: float, x: float, y: float, tracking: float = 0.0, anchor: str = "start") -> tuple[str, float]:
        x0, glyph_names, advances, total, track = self._layout(text, size, x, y, tracking, anchor)
        scale = size / self.upem
        pen = SVGPathPen(self.gs, ntos=lambda v: n(v))
        cursor = x0
        for gname, adv in zip(glyph_names, advances):
            tpen = TransformPen(pen, (scale, 0, 0, -scale, cursor, y))
            self.gs[gname].draw(tpen)
            cursor += adv + track
        return pen.getCommands(), total


class Art:
    """Accumulates SVG fragments and writes a compact standalone file."""

    def __init__(self, width: int, height: int, p: dict, label: str, *, transparent: bool = True):
        self.w, self.h, self.p, self.label = width, height, p, label
        self.transparent = transparent
        self.defs: list[str] = []
        self.body: list[str] = []
        self._ids = 0

    def uid(self, prefix: str = "c") -> str:
        self._ids += 1
        return f"{prefix}{self._ids}"

    def add(self, s: str) -> None:
        self.body.append(s)

    def raw(self, s: str) -> None:
        self.body.append(s)

    # ---- shapes -----------------------------------------------------------
    def path(self, d: str, fill: str = "none", stroke: str | None = None, sw: float = 2.6,
             *, opacity: float | None = None, extra: str = "", **attrs) -> None:
        p = self.p
        if stroke == "ink":
            stroke = p["ink"]
        elif stroke == "detail":
            stroke = p["detail"]
        parts = [f'd="{d}"', f'fill="{fill}"']
        if stroke and stroke != "none":
            parts += [f'stroke="{stroke}"', f'stroke-width="{n(sw)}"', 'stroke-linecap="round"', 'stroke-linejoin="round"']
        if opacity is not None:
            parts.append(f'opacity="{n(opacity)}"')
        dash = attrs.pop("dash", None)
        if dash:
            parts.append(f'stroke-dasharray="{dash}"')
        for k, v in attrs.items():
            parts.append(f'{k.replace("_", "-")}="{v}"')
        if extra:
            parts.append(extra)
        self.add("<path " + " ".join(parts) + "/>")

    def line(self, x1, y1, x2, y2, stroke="ink", sw=2.4, *, dash: str | None = None, opacity: float | None = None) -> None:
        d = f"M {n(x1)} {n(y1)} L {n(x2)} {n(y2)}"
        extra = f'stroke-dasharray="{dash}"' if dash else ""
        self.path(d, "none", stroke, sw, opacity=opacity, extra=extra)

    def poly(self, pts, fill="none", stroke="ink", sw=2.6, *, closed=True) -> None:
        d = "M " + " L ".join(f"{n(x)} {n(y)}" for x, y in pts) + (" Z" if closed else "")
        self.path(d, fill, stroke, sw)

    def circle(self, cx, cy, r, fill="none", stroke=None, sw=2.6, *, opacity: float | None = None) -> None:
        p = self.p
        if stroke == "ink":
            stroke = p["ink"]
        elif stroke == "detail":
            stroke = p["detail"]
        parts = [f'cx="{n(cx)}"', f'cy="{n(cy)}"', f'r="{n(r)}"', f'fill="{fill}"']
        if stroke and stroke != "none":
            parts += [f'stroke="{stroke}"', f'stroke-width="{n(sw)}"']
        if opacity is not None:
            parts.append(f'opacity="{n(opacity)}"')
        self.add("<circle " + " ".join(parts) + "/>")

    def ellipse(self, cx, cy, rx, ry, fill="none", stroke=None, sw=2.6, *, opacity: float | None = None,
                transform: str | None = None) -> None:
        p = self.p
        if stroke == "ink":
            stroke = p["ink"]
        elif stroke == "detail":
            stroke = p["detail"]
        parts = [f'cx="{n(cx)}"', f'cy="{n(cy)}"', f'rx="{n(rx)}"', f'ry="{n(ry)}"', f'fill="{fill}"']
        if stroke and stroke != "none":
            parts += [f'stroke="{stroke}"', f'stroke-width="{n(sw)}"']
        if opacity is not None:
            parts.append(f'opacity="{n(opacity)}"')
        if transform:
            parts.append(f'transform="{transform}"')
        self.add("<ellipse " + " ".join(parts) + "/>")

    def rect(self, x, y, w, h, rx=0, fill="none", stroke=None, sw=2.6, *, opacity: float | None = None,
             transform: str | None = None, dash: str | None = None) -> None:
        p = self.p
        if stroke == "ink":
            stroke = p["ink"]
        elif stroke == "detail":
            stroke = p["detail"]
        parts = [f'x="{n(x)}"', f'y="{n(y)}"', f'width="{n(w)}"', f'height="{n(h)}"', f'rx="{n(rx)}"', f'fill="{fill}"']
        if stroke and stroke != "none":
            parts += [f'stroke="{stroke}"', f'stroke-width="{n(sw)}"', 'stroke-linejoin="round"']
        if opacity is not None:
            parts.append(f'opacity="{n(opacity)}"')
        if transform:
            parts.append(f'transform="{transform}"')
        if dash:
            parts.append(f'stroke-dasharray="{dash}"')
        self.add("<rect " + " ".join(parts) + "/>")

    def g(self, transform: str | None = None, extra: str = "") -> "Group":
        return Group(self, transform, extra)

    # ---- reusable little motifs ------------------------------------------
    def sparkle(self, cx, cy, r, fill="none", stroke="ink", sw=2.0, *, rot=0) -> None:
        """Four-point editorial sparkle with concave sides."""
        a = r
        b = r * 0.24
        pts = [
            (0, -a), (b, -b), (a, 0), (b, b),
            (0, a), (-b, b), (-a, 0), (-b, -b),
        ]
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        d = []
        for i, (x, y) in enumerate(pts):
            xr, yr = x * ca - y * sa + cx, x * sa + y * ca + cy
            d.append(("M" if i == 0 else "L") + f" {n(xr)} {n(yr)}")
        self.path(" ".join(d) + " Z", fill, stroke, sw)

    def star4(self, cx, cy, r, fill="ink", rot=0) -> None:
        self.sparkle(cx, cy, r, fill, "none", 0, rot=rot)

    def plus(self, cx, cy, r, stroke="ink", sw=2.2) -> None:
        self.line(cx - r, cy, cx + r, cy, stroke, sw)
        self.line(cx, cy - r, cx, cy + r, stroke, sw)

    def dots(self, pts, r=2.2, fill="ink") -> None:
        for x, y in pts:
            self.circle(x, y, r, fill)

    def cloud_line(self, d, color="ink", sw=2.0, dash="2 9", opacity=1.0) -> None:
        if color == "ink":
            color = self.p["ink"]
        extra = f'stroke-dasharray="{dash}"' if dash else ""
        if opacity < 1:
            extra += f' opacity="{n(opacity)}"'
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{n(sw)}" stroke-linecap="round" stroke-linejoin="round" {extra}/>')

    # ---- output -----------------------------------------------------------
    def render(self, bg: str | None = None) -> str:
        p = self.p
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" aria-label="{escape(self.label)}">',
            f'<title>{escape(self.label)}</title>',
        ]
        if self.defs:
            parts.append("<defs>" + "".join(self.defs) + "</defs>")
        if bg:
            parts.append(f'<rect x="0" y="0" width="{self.w}" height="{self.h}" fill="{bg}"/>')
        parts.extend(self.body)
        parts.append("</svg>")
        return "\n".join(parts) + "\n"


class Group:
    def __init__(self, art: Art, transform: str | None = None, extra: str = ""):
        self.art, self.transform, self.extra = art, transform, extra

    def __enter__(self):
        attrs = []
        if self.transform:
            attrs.append(f'transform="{self.transform}"')
        if self.extra:
            attrs.append(self.extra)
        self.art.add("<g" + (" " + " ".join(attrs) if attrs else "") + ">")
        return self.art

    def __exit__(self, *exc):
        self.art.add("</g>")
        return False

"""Illustrated README scenes for readme-refit (The Refit Fox atelier)."""
from __future__ import annotations

from artlib import Art, Outliner, PALETTES, n
from motifs import fox


def ground(art: Art, y: float, segments, sw: float = 2.3, opacity: float = 0.28) -> None:
    for x1, x2 in segments:
        art.path(f"M {n(x1)} {n(y)} C {n(x1 + (x2 - x1) * 0.3)} {n(y + 4)} {n(x1 + (x2 - x1) * 0.7)} {n(y - 3)} {n(x2)} {n(y + 1)}",
                 "none", "ink", sw, opacity=opacity)


def text(art: Art, font: Outliner, s: str, size: float, x: float, y: float, fill: str, *,
         tracking: float = 0.0, anchor: str = "start", opacity: float | None = None) -> None:
    d, _ = font.path(s, size, x, y, tracking, anchor)
    art.path(d, fill, None, 0, opacity=opacity)


def lines(art: Art, x: float, y: float, widths, *, fill: str, h: float = 8.0, gap: float = 17.0, opacity: float = 0.6) -> None:
    """The same content bars, reused identically on the BEFORE and AFTER pages."""
    for i, w in enumerate(widths):
        art.rect(x, y + i * gap, w, h, h / 2, fill, None, opacity=opacity)


def pin(art: Art, x, y, color, rot=0, s=1.0) -> None:
    p = art.p
    with art.g(f"translate({n(x)} {n(y)}) rotate({n(rot)}) scale({n(s)})"):
        art.circle(3.5, 5.5, 7, p["detail"], None, 0, opacity=0.16)
        art.circle(0, 0, 7.2, color, "ink", 2.4)
        art.circle(-2.1, -2.1, 2.0, "#FFFFFF", None, 0, opacity=0.65)


def sparkles(art: Art, items) -> None:
    p = art.p
    for kind, x, y, r, col in items:
        if kind == "star":
            art.star4(x, y, r, p[col])
        elif kind == "plus":
            art.plus(x, y, r, p[col], 2.3)
        else:
            art.circle(x, y, r, p[col])


# ---------------------------------------------------------------------------
# HERO / BANNER
# ---------------------------------------------------------------------------

def hero(theme: str, fonts: dict[str, Outliner]) -> str:
    p = PALETTES[theme]
    disp, ital, inter = fonts["disp"], fonts["ital"], fonts["inter"]
    a = Art(1200, 312, p, "README Refit — a reusable skill, version 1.0.1. Keep the copy, lift the page. Nine reference manuals, eighty README art directions and five stdlib scripts, with the Refit Fox bookbinder on the right.")
    # backing + card
    a.rect(10, 15, 1180, 290, 36, p["card_shadow"], None)
    a.rect(8, 8, 1184, 288, 36, p["card"], p["edge"], 2.8)
    # kicker
    a.star4(48, 58, 5.5, p["kicker"])
    text(a, inter, "A README ATELIER  ·  V1.0.1", 13, 62, 63, p["kicker"], tracking=0.11)
    # title
    text(a, disp, "README Refit", 92, 58, 148, p["ink"], tracking=-0.02)
    text(a, ital, "Keep the copy. Lift the page.", 27, 63, 195, p["ink"], opacity=0.92)
    # underline + chips
    a.path("M 63 217 C 150 225 290 223 420 217", "none", "ink", 2.4, opacity=0.35)
    a.path("M 63 217 C 80 218 96 219 112 219", "none", p["coral"], 4.4)
    for i, col in enumerate(["coral", "saffron", "olive", "periwinkle"]):
        a.circle(318 + i * 20, 218, 5.2, p[col])
    # divider
    a.line(752, 52, 752, 250, "ink", 1.8, dash="1 9", opacity=0.38)
    # stats
    stats = [("09", "reference manuals", "olive"), ("80", "art directions", "coral"), ("05", "stdlib scripts", "periwinkle_deep")]
    for i, (num, lab, col) in enumerate(stats):
        y = 108 + i * 58
        text(a, disp, num, 46, 776, y, p["ink"])
        text(a, inter, lab, 14.5, 838, y - 5, p["muted"])
        a.line(838, y + 8, 856 + i * 4, y + 8, p[col], 3.2)
    # fox
    fox(a, 1078, 274, 0.61, pose="hold")
    # sparkles
    sparkles(a, [("star", 946, 70, 8, "saffron"), ("star", 1148, 94, 5, "coral"), ("plus", 930, 230, 5, "olive")])
    return a.render()


# ---------------------------------------------------------------------------
# SCENE 1 · REFIT (before → bindery → after, same text bars)
# ---------------------------------------------------------------------------

def scene_refit(theme: str, inter: Outliner) -> str:
    p = PALETTES[theme]
    a = Art(1200, 412, p, "The Refit Fox at a bindery table between two README pages: the plain BEFORE sheet and the styled AFTER sheet share the exact same six text lines, showing the copy is unchanged while layout and illustration are added. Coral ribbon, books, thread spool, scissors and a seal sit on the table.")
    ground(a, 380, [(28, 150), (150, 320), (800, 980), (960, 1172)])

    # ---------- BEFORE sheet (plain; same 6 lines as AFTER) -----------
    bx, by, bw, bh = 58, 104, 232, 240
    with a.g(f"translate({bx} {by}) rotate(-2.5 {bw/2} {bh/2})"):
        a.rect(8, 9, bw, bh, 16, p["card_shadow"], None)
        a.rect(0, 0, bw, bh, 16, p["paper"], "ink", 3.2)
        # plain paperclip
        a.path("M 178 14 C 194 6 206 20 194 32 L 174 52 C 164 60 152 48 161 40 L 180 22 C 185 17 192 23 187 28 L 170 44",
               "none", p["slate"], 2.8)
        # dull header
        a.rect(24, 28, 124, 13, 5, p["detail"], None, opacity=0.75)
        a.rect(24, 49, 86, 8, 4, p["detail"], None, opacity=0.36)
        # a single flat divider line
        a.line(24, 72, 208, 72, p["detail"], 1.6, opacity=0.22)
        # SAME 6 text bars, anchored 86 from the bottom (global y = 258)
        bars_y = bh - 86
        lines(a, 24, bars_y, [150, 184, 122, 174, 138, 96], fill=p["detail"], opacity=0.55)
        # a dull blank frame where AFTER adds visual structure
        a.rect(24, 112, 184, 36, 8, p["card_deep"], p["ink"], 1.8, opacity=0.9)
        a.line(36, 130, 150, 130, p["slate_soft"], 3.0)
    # BEFORE chip
    a.rect(72, 82, 76, 24, 12, p["card"], p["ink"], 2.4)
    text(a, inter, "BEFORE", 11, 110, 98, p["ink"], tracking=0.12, anchor="middle")

    # ---------- AFTER sheet (styled; exact same 6 bars at same global y) ----
    ax, ay, aw, ah = 876, 62, 244, 282
    with a.g(f"translate({ax} {ay}) rotate(2.2 {aw/2} {ah/2})"):
        a.rect(9, 10, aw, ah, 18, p["periwinkle"], "ink", 2.8)
        a.rect(0, 0, aw, ah, 18, p["paper"], "ink", 3.3)
        # mini styled hero strip
        a.rect(16, 16, aw - 32, 86, 12, p["butter"], "ink", 2.8)
        cid = a.uid("afterhero")
        a.defs.append(f'<clipPath id="{cid}"><rect x="16" y="16" width="{aw-32}" height="86" rx="12"/></clipPath>')
        with a.g(extra=f'clip-path="url(#{cid})"'):
            a.circle(190, 44, 17, p["coral"], p["ink"], 2.4)
            a.path("M 4 104 C 44 70 78 68 112 86 C 134 68 164 70 190 88 C 212 74 236 78 268 104 L 268 110 L 4 110 Z",
                   p["olive"], p["ink"], 2.4)
            a.star4(42, 38, 8, p["paper"])
        a.rect(16, 16, aw - 32, 86, 12, "none", p["ink"], 3.0)
        # bookmark ribbon from the hero strip
        a.path(f"M {aw - 58} 16 L {aw - 40} 16 L {aw - 40} 54 L {aw - 49} 46 L {aw - 58} 54 Z", p["coral"], p["ink"], 2.4)
        # badge row
        for i, col in enumerate(["olive", "coral", "saffron", "periwinkle_deep"]):
            a.rect(16 + i * 44, 112, 36, 12, 6, p[col], p["ink"], 1.9)
        # two mini cards (illustration + text)
        a.rect(16, 134, 94, 30, 8, p["sage"], p["ink"], 2.2)
        a.circle(36, 149, 7, p["paper"], p["ink"], 2.0)
        a.star4(36, 149, 4.2, p["olive"])
        a.line(52, 146, 96, 146, p["detail"], 2.2, opacity=0.45)
        a.line(52, 154, 82, 154, p["detail"], 2.2, opacity=0.45)
        a.rect(118, 134, aw - 134, 30, 8, p["paper2"], p["ink"], 2.2)
        a.path("M 130 156 L 144 146 L 156 151 L 170 140 L 184 146 L 198 139", "none", p["ochre"], 2.6)
        # SAME 6 text bars, anchored 86 from bottom → global y = 62+282-86 = 258
        bars_y = ah - 86
        lines(a, 16, bars_y, [150, 184, 122, 174, 138, 96], fill=p["detail"], opacity=0.78)
        # approval seal
        with a.g(f"translate({aw - 18} {ah - 46}) rotate(8)"):
            a.circle(0, 0, 21, p["olive"], p["ink"], 3.0)
            a.circle(0, 0, 14, "none", p["ink"], 1.6, opacity=0.4)
            a.path("M -8 0 L -2 6 L 9 -6", "none", p["cream"] if theme == "light" else "#17343C", 4.0)
    # AFTER chip
    a.rect(892, 40, 66, 24, 12, p["card"], p["ink"], 2.4)
    text(a, inter, "AFTER", 11, 925, 56, p["ink"], tracking=0.12, anchor="middle")

    # ---------- ribbon strip connecting pages through the table ----------
    a.path("M 292 286 C 350 304 412 312 478 300 L 478 326 C 410 338 350 330 292 310 Z", p["paper2"], p["ink"], 2.8)
    a.path("M 300 298 C 355 314 412 318 472 309", "none", p["detail"], 2.0, dash="5 6", opacity=0.65)
    a.path("M 742 302 C 800 318 846 308 878 292 L 884 314 C 846 332 796 340 742 326 Z", p["paper"], "ink", 2.8)
    a.path("M 750 312 C 800 326 844 318 874 303", "none", p["detail"], 2.0, dash="5 6", opacity=0.65)
    a.path("M 862 300 L 876 298 L 870 310", "none", p["coral"], 3.0)

    # ---------- bindery table -------------------------------------------
    # legs
    a.line(494, 360, 494, 380, "ink", 5.0)
    a.line(722, 360, 722, 380, "ink", 5.0)
    # cabinet body
    a.rect(478, 288, 258, 74, 10, p["paper2"], "ink", 3.2)
    a.rect(492, 300, 230, 24, 6, p["paper"], "ink", 2.2, opacity=0.95)
    a.circle(607, 312, 3.6, p["ochre"], p["ink"], 1.8)
    a.rect(492, 332, 110, 20, 5, p["butter"], p["ink"], 2.2)
    a.rect(612, 332, 110, 20, 5, p["periwinkle"], p["ink"], 2.2)
    a.line(502, 342, 560, 342, "detail", 2.0, opacity=0.4)
    a.line(622, 342, 684, 342, "detail", 2.0, opacity=0.4)
    # table top
    a.rect(458, 272, 298, 18, 7, p["butter"], "ink", 3.2)
    a.line(474, 281, 580, 281, "detail", 1.8, opacity=0.35)

    # fox behind the cabinet (baseline hidden behind cabinet)
    fox(a, 612, 356, 0.95, pose="wave")

    # props on table: books (left), thread spool + scissors (right)
    a.rect(476, 258, 54, 12, 3, p["periwinkle"], "ink", 2.6)
    a.rect(482, 246, 46, 12, 3, p["coral"], "ink", 2.6)
    a.rect(488, 236, 38, 10, 3, p["olive"], "ink", 2.6)
    # spool
    with a.g("translate(704 248)"):
        a.rect(-13, -18, 26, 34, 5, p["coral"], "ink", 2.8)
        a.rect(-18, -23, 36, 8, 4, p["butter"], "ink", 2.5)
        a.rect(-18, 14, 36, 8, 4, p["butter"], "ink", 2.5)
        a.path("M -8 -8 L 8 -8 M -8 0 L 8 0", "none", p["detail"], 1.8, opacity=0.45)
    # thread from spool to fox/page
    a.path("M 692 240 C 660 224 644 236 628 252 C 606 274 566 266 548 280", "none", p["coral"], 2.7)
    # little scissors on table
    with a.g("translate(736 270) rotate(-12) scale(0.52)"):
        a.ellipse(-46, -14, 20, 12, "none", p["ink"], 8.5, transform="rotate(-14 -46 -14)")
        a.ellipse(-46, -14, 20, 12, "none", p["coral"], 4.0, transform="rotate(-14 -46 -14)")
        a.ellipse(-42, 16, 20, 12, "none", p["ink"], 8.5, transform="rotate(14 -42 16)")
        a.ellipse(-42, 16, 20, 12, "none", p["coral"], 4.0, transform="rotate(14 -42 16)")
        a.path("M -8 2 L 72 -18 L 64 -4 L -2 -1 Z", p["paper"], p["ink"], 2.8)
        a.path("M -8 -2 L 68 19 L 58 7 L 0 2 Z", p["paper2"], p["ink"], 2.8)
        a.circle(0, 0, 5.6, p["saffron"], p["ink"], 2.4)
    # pin & sparkles
    pin(a, 338, 110, p["coral"], -14, 0.8)
    pin(a, 846, 84, p["olive"], 12, 0.8)
    sparkles(a, [("star", 420, 150, 8, "saffron"), ("star", 798, 140, 7, "coral"), ("plus", 352, 224, 5, "olive"), ("dot", 814, 214, 4, "periwinkle_deep"), ("plus", 1140, 170, 5, "ink")])
    return a.render()


# ---------------------------------------------------------------------------
# SCENE 2 · PIPELINE (5 numbered stations)
# ---------------------------------------------------------------------------

def _badge(a: Art, x: float, y: float, label: str, font: Outliner, accent: str) -> None:
    p = a.p
    a.line(x, y - 44, x, y - 25, "ink", 2.0, dash="2 6", opacity=0.5)
    a.circle(x, y, 23, p["paper"], "ink", 3.2)
    a.circle(x + 19, y - 17, 5.6, p[accent], "ink", 2.2)
    d, _ = font.path(label, 28, x, y + 9.5, 0.0, "middle")
    a.path(d, p["detail"], None, 0)


def scene_pipeline(theme: str, num_font: Outliner) -> str:
    p = PALETTES[theme]
    a = Art(1200, 386, p, "Five numbered stations of README Refit: 01 scan the repository, 02 lock the existing content, 03 rearrange structure, 04 add editorial SVG, 05 verify with diff and seal. Stitched coral thread connects them.")
    # stitched thread behind
    thread = ("M 28 304 C 96 326 160 294 204 268 C 252 240 296 250 330 270 C 368 292 396 226 432 202 "
              "C 470 178 506 196 532 238 C 558 282 584 284 622 262 C 664 238 686 200 730 198 "
              "C 776 196 792 242 826 264 C 862 288 898 268 928 234 C 962 196 1012 204 1058 236 C 1094 260 1132 250 1172 216")
    a.path(thread, "none", p["coral"], 3.0, dash="3 10", opacity=0.95)
    a.path("M 1166 214 L 1178 212 L 1172 223", "none", p["coral"], 3.0)
    ground(a, 306, [(42, 196), (274, 430), (506, 664), (736, 894), (962, 1168)], sw=2.2, opacity=0.24)

    # ===== 01 scan =======================================================
    with a.g("translate(44 108)"):
        with a.g("rotate(-4 62 80)"):
            a.rect(54, 12, 116, 150, 12, p["periwinkle"], "ink", 2.8)
        with a.g("rotate(3 66 88)"):
            a.rect(0, 0, 134, 166, 12, p["paper"], "ink", 3.2)
            a.rect(52, -10, 34, 20, 6, p["saffron"], "ink", 2.6)
            a.rect(18, 22, 40, 6, 3, p["ochre"], None)
            a.rect(18, 38, 74, 9, 4, p["detail"], None)
            for i in range(3):
                yy = 62 + i * 24
                a.rect(18, yy, 15, 15, 4, p["card_deep"], p["detail"], 2.0)
                a.path(f"M 21 {yy + 8} l 4 4 l 8 -9", "none", p["olive"], 2.6)
                a.line(42, yy + 4, 112 - i * 8, yy + 4, p["detail"], 2.4, opacity=0.45)
                a.line(42, yy + 11, 96 - i * 8, yy + 11, p["detail"], 2.0, opacity=0.3)
        # magnifier
        a.line(146, 162, 182, 198, "ink", 9.5)
        a.line(146, 162, 182, 198, p["ochre"], 5.2)
        a.circle(126, 142, 30, p["glass"], "ink", 4.4, opacity=0.35)
        a.circle(126, 142, 30, "none", "ink", 4.4)
        a.circle(126, 142, 24, "none", p["gold"], 2.3)
        a.path("M 110 132 C 115 122 125 118 136 119", "none", p["paper"], 3.2)
        a.star4(154, 48, 8, p["coral"])
        a.plus(8, 118, 5, p["olive"], 2.2)
    _badge(a, 122, 344, "01", num_font, "coral")

    # ===== 02 lock baseline ==============================================
    with a.g("translate(272 100)"):
        with a.g("rotate(3 70 86)"):
            a.rect(8, 8, 128, 168, 13, p["butter"], "ink", 2.8)
        with a.g("rotate(-3 68 88)"):
            a.rect(0, 0, 136, 168, 13, p["paper"], "ink", 3.2)
            a.rect(40, -10, 56, 22, 7, p["olive"], "ink", 2.8)
            a.path("M 58 -4 h 20", "none", p["cream"] if theme == "light" else p["detail"], 2.6)
            a.rect(18, 24, 44, 6, 3, p["kicker"], None)
            lines(a, 18, 40, [98, 88, 102, 76, 92], fill=p["detail"], h=7, gap=15, opacity=0.45)
            a.line(18, 128, 118, 128, p["detail"], 1.8, opacity=0.25)
            lines(a, 18, 136, [70, 86], fill=p["detail"], h=7, gap=13, opacity=0.4)
        # padlock
        with a.g("translate(68 134) rotate(-6)"):
            a.path("M -16 -8 C -16 -40 16 -40 16 -8", "none", "ink", 8.5)
            a.path("M -16 -8 C -16 -40 16 -40 16 -8", "none", p["saffron"], 4.2)
            a.rect(-26, -10, 52, 42, 10, p["olive"], "ink", 3.2)
            a.circle(0, 8, 6.2, p["paper"], "ink", 2.2)
            a.path("M 0 11 L 0 21", "none", p["ink"], 3.0)
            a.star4(28, -32, 6, p["gold"])
        a.star4(8, 56, 7, p["saffron"])
        a.plus(142, 152, 5, p["coral"], 2.2)
    _badge(a, 338, 344, "02", num_font, "olive")

    # ===== 03 structure ===================================================
    with a.g("translate(498 108)"):
        # back tall page
        with a.g("rotate(4 72 86)"):
            a.rect(8, 6, 136, 166, 12, p["sage"], "ink", 2.8)
        # three layout cards
        with a.g("rotate(-3 62 80)"):
            a.rect(0, 0, 136, 166, 12, p["paper"], "ink", 3.2)
            a.rect(14, 16, 108, 40, 8, p["coral"], "ink", 2.6)
            a.circle(36, 34, 8, p["paper"], "ink", 2.0)
            a.path("M 24 48 C 38 36 50 36 62 44 C 72 38 84 38 94 46 C 104 40 114 42 122 48 L 122 56 L 14 56 L 14 48 Z", p["olive"], p["ink"], 2.2)
            a.star4(98, 28, 5, p["paper"])
            a.rect(14, 66, 50, 34, 7, p["butter"], p["ink"], 2.4)
            a.rect(72, 66, 50, 34, 7, p["periwinkle"], p["ink"], 2.4)
            a.rect(14, 108, 34, 30, 7, p["paper2"], p["ink"], 2.2)
            a.rect(54, 108, 68, 30, 7, p["paper2"], p["ink"], 2.2)
            a.line(64, 118, 110, 118, p["detail"], 2.2, opacity=0.45)
            a.line(64, 126, 96, 126, p["detail"], 2.2, opacity=0.45)
            lines(a, 14, 146, [78, 52], fill=p["detail"], h=5, gap=9, opacity=0.3)
        # layout arrows / gutter marks
        a.path("M 150 42 L 166 42 M 158 34 L 166 42 L 158 50", "none", p["coral"], 2.8)
        a.path("M 150 100 L 166 100 M 158 92 L 166 100 L 158 108", "none", p["coral"], 2.8)
        a.star4(154, 150, 7, p["saffron"])
        a.plus(16, 26, 5, p["olive"], 2.2)
    _badge(a, 566, 344, "03", num_font, "saffron")

    # ===== 04 illustration / SVG ==========================================
    with a.g("translate(734 104)"):
        # browser card
        with a.g("rotate(-3 70 74)"):
            a.rect(8, 8, 142, 128, 14, p["periwinkle"], "ink", 2.8)
        with a.g("rotate(2.5 68 72)"):
            a.rect(0, 0, 144, 128, 14, p["paper"], "ink", 3.2)
            a.path("M 14 0 L 130 0 C 138 0 144 6 144 14 L 144 26 L 0 26 L 0 14 C 0 6 6 0 14 0 Z", p["paper2"], "ink", 2.6)
            a.line(0, 26, 144, 26, "ink", 2.2)
            for i, col in enumerate(["coral", "saffron", "olive"]):
                a.circle(16 + i * 12, 14, 4.0, p[col], p["ink"], 1.8)
            a.rect(52, 8, 80, 11, 5.5, p["paper"], p["detail"], 1.7)
            a.rect(12, 36, 120, 46, 8, p["butter"], p["ink"], 2.4)
            a.circle(108, 52, 9, p["coral"], p["ink"], 2.0)
            a.path("M 12 82 C 34 62 52 62 68 72 C 82 62 98 64 112 74 C 124 66 134 68 144 78 L 144 84 L 12 84 Z", p["olive"], p["ink"], 2.2)
            a.rect(12, 92, 54, 7, 3.5, p["detail"], None)
            a.line(12, 106, 58, 106, p["detail"], 2.0, opacity=0.4)
            a.rect(94, 98, 38, 16, 8, p["olive"], p["ink"], 2.2)
        # swatch fan
        with a.g("translate(118 146) rotate(-6)"):
            for ang, fill in [(-24, "periwinkle"), (-8, "butter"), (8, "sage")]:
                with a.g(f"rotate({ang})"):
                    a.rect(-15, -62, 30, 58, 7, p[fill], "ink", 2.6)
                    a.circle(0, -43, 8, p["paper"], "ink", 1.8)
            a.circle(0, -4, 7, p["coral"], "ink", 2.4)
        # pen nib
        with a.g("translate(174 112) rotate(34)"):
            a.path("M -7 -36 L 7 -36 L 11 14 L 0 36 L -11 14 Z", p["saffron"], "ink", 2.8)
            a.line(0, -20, 0, 20, "ink", 2.2)
            a.circle(0, 10, 3.2, p["paper"], "ink", 1.8)
        a.star4(42, 22, 9, p["coral"])
        a.star4(176, 150, 6, p["saffron"])
    _badge(a, 804, 344, "04", num_font, "coral")

    # ===== 05 verify ======================================================
    with a.g("translate(966 102)"):
        with a.g("rotate(5 66 80)"):
            a.rect(8, 8, 130, 160, 12, p["butter"], "ink", 2.8)
        with a.g("rotate(-3 62 82)"):
            a.rect(0, 0, 130, 164, 12, p["paper"], "ink", 3.2)
            a.rect(16, 18, 60, 8, 4, p["detail"], None)
            # diff rows: before & after lines equal + check
            for i in range(5):
                yy = 42 + i * 21
                a.circle(25, yy, 6.5, p["olive"], p["ink"], 2.0)
                a.path(f"M 21.5 {yy} l 2.8 3 l 5 -6", "none", p["cream"] if theme == "light" else p["detail"], 2.2)
                a.line(38, yy, 110 - (i % 2) * 14, yy, p["detail"], 2.6, opacity=0.5)
            a.path("M 16 146 L 104 146", "none", p["coral"], 3.0, dash="5 5")
        # seal
        with a.g("translate(128 122) rotate(8)"):
            a.circle(0, 0, 28, p["olive"], "ink", 3.2)
            a.circle(0, 0, 19, "none", p["ink"], 1.8, opacity=0.4)
            a.path("M -11 0 L -3 8 L 12 -8", "none", p["cream"] if theme == "light" else "#17343C", 4.6)
        # magnifier small
        a.circle(8, 152, 17, p["glass"], "ink", 4.0, opacity=0.35)
        a.circle(8, 152, 17, "none", "ink", 4.0)
        a.line(20, 164, 38, 182, "ink", 7.5)
        a.line(20, 164, 38, 182, p["ochre"], 4.0)
        a.star4(186, 42, 8, p["saffron"])
        a.plus(154, 24, 5, p["coral"], 2.2)
    _badge(a, 1042, 344, "05", num_font, "olive")

    # small fillers
    sparkles(a, [("dot", 246, 106, 4, "olive"), ("star", 462, 118, 7, "saffron"), ("dot", 706, 86, 4, "coral"), ("plus", 940, 120, 5, "periwinkle_deep")])
    return a.render()


# ---------------------------------------------------------------------------
# SCENE 3 · ATLAS (six style tiles + fox pointing)
# ---------------------------------------------------------------------------

def scene_atlas(theme: str, disp: Outliner) -> str:
    p = PALETTES[theme]
    a = Art(1200, 392, p, "Six sample cards on a narrow shelf show different README art directions — editorial serif, terminal, blueprint, risograph, pixel and botanical — while the Refit Fox points at them with a pencil, showing the atlas offers many directions rather than one fixed look.")
    ground(a, 350, [(30, 150), (160, 330), (360, 520), (540, 700), (720, 890), (910, 1180)])
    # shelf rail
    a.rect(72, 300, 800, 12, 6, p["butter"], "ink", 3.0)
    a.line(92, 312, 92, 340, "ink", 5.0)
    a.line(846, 312, 846, 340, "ink", 5.0)
    a.line(108, 326, 836, 326, "ink", 3.0, opacity=0.5)

    # card 1 — editorial serif "Aa"
    with a.g("translate(112 152) rotate(-3 52 76)"):
        a.rect(7, 8, 104, 148, 12, p["card_shadow"], None)
        a.rect(0, 0, 104, 148, 12, p["paper"], "ink", 3.0)
        text(a, disp, "Aa", 58, 52, 78, p["detail"], anchor="middle")
        a.rect(18, 92, 40, 5, 2.5, p["coral"], None)
        a.line(18, 106, 84, 106, p["detail"], 2.2, opacity=0.4)
        a.line(18, 116, 66, 116, p["detail"], 2.2, opacity=0.4)
        a.rect(-6, -6, 34, 12, 2, p["coral"], p["ink"], 1.9, opacity=0.92, transform="rotate(-8 11 0)")
    # card 2 — terminal
    with a.g("translate(244 144) rotate(2 54 78)"):
        a.rect(7, 8, 108, 156, 12, p["card_shadow"], None)
        a.rect(0, 0, 108, 156, 12, p["teal"], p["ink"], 3.0)
        a.path("M 14 1 L 94 1", "none", p["ink"], 1.6, opacity=0.2)
        for i, col in enumerate(["coral", "saffron", "mint"]):
            a.circle(15 + i * 11, 14, 3.8, p[col], None, 0)
        a.path("M 16 38 L 26 46 L 16 54", "none", p["mint"], 3.4)
        a.line(31, 54, 46, 54, p["mint"], 3.4)
        a.rect(16, 68, 62, 8, 4, p["card"], None, opacity=0.85)
        a.rect(16, 84, 44, 8, 4, p["card"], None, opacity=0.4)
        a.rect(16, 100, 70, 8, 4, p["card"], None, opacity=0.4)
        a.circle(62, 120, 4.2, p["mint"], None, 0)
        a.rect(56, 110, 8, 13, 2, p["saffron"], None)
        a.line(16, 134, 86, 134, p["card"], 1.8, dash="3 5", opacity=0.3)
        a.rect(36, -7, 34, 12, 2, p["butter"], p["ink"], 1.9, transform="rotate(5 53 0)")
    # card 3 — blueprint
    with a.g("translate(372 150) rotate(-1.5 54 76)"):
        a.rect(7, 8, 108, 150, 12, p["card_shadow"], None)
        a.rect(0, 0, 108, 150, 12, p["periwinkle_deep"], p["ink"], 3.0)
        for i in range(1, 5):
            a.line(8 + i * 18, 8, 8 + i * 18, 142, p["paper"], 1.0, opacity=0.22)
        for i in range(1, 6):
            a.line(8, 10 + i * 22, 100, 10 + i * 22, p["paper"], 1.0, opacity=0.22)
        a.rect(22, 46, 60, 46, 6, "none", p["paper"], 3.0)
        a.path("M 22 92 L 82 92 M 40 46 L 40 92 M 64 46 L 64 92", "none", p["paper"], 2.2)
        a.path("M 16 116 L 92 116 M 16 126 L 68 126", "none", p["paper"], 2.4, opacity=0.75)
        a.circle(88, 108, 5, p["coral"], p["ink"], 2.0)
        a.rect(64, -6, 38, 12, 2, p["saffron"], p["ink"], 1.9, transform="rotate(-4 83 0)")
    # card 4 — risograph
    with a.g("translate(500 144) rotate(2 54 78)"):
        a.rect(7, 8, 108, 156, 12, p["card_shadow"], None)
        a.rect(0, 0, 108, 156, 12, p["butter"], p["ink"], 3.0)
        a.circle(42, 56, 27, p["coral"], p["ink"], 3.0, opacity=0.92)
        a.circle(64, 70, 27, p["periwinkle"], p["ink"], 3.0, opacity=0.9)
        a.circle(48, 48, 6, p["coral"], None, 0)
        for i in range(4):
            for j in range(2):
                a.circle(18 + i * 12, 112 + j * 11, 2.4, p["detail"], None, 0, opacity=0.5)
        a.rect(18, 130, 70, 7, 3.5, p["detail"], None)
        a.rect(40, -6, 34, 12, 2, p["sage"], p["ink"], 1.9, transform="rotate(-5 57 0)")
    # card 5 — pixel
    with a.g("translate(628 148) rotate(-2 52 76)"):
        a.rect(7, 8, 104, 152, 12, p["card_shadow"], None)
        a.rect(0, 0, 104, 152, 12, p["paper"], "ink", 3.0)
        # pixel heart (5x5 grid units 11)
        heart = ["01101", "11111", "11111", "01110", "00100"]
        for r, row in enumerate(heart):
            for c, ch in enumerate(row):
                if ch == "1":
                    a.rect(21 + c * 11, 32 + r * 11, 9, 9, 1.5, p["coral"] if r < 3 else p["saffron"], p["detail"], 1.6)
        a.rect(18, 106, 32, 8, 2, p["detail"], None)
        a.rect(18, 120, 50, 8, 2, p["detail"], None, opacity=0.5)
        a.rect(54, 120, 20, 8, 2, p["olive"], None)
        a.rect(38, -6, 34, 12, 2, p["periwinkle"], p["ink"], 1.9, transform="rotate(4 55 0)")
    # card 6 — botanical
    with a.g("translate(756 150) rotate(2.5 52 74)"):
        a.rect(7, 8, 104, 148, 12, p["card_shadow"], None)
        a.rect(0, 0, 104, 148, 12, p["olive"], p["ink"], 3.0)
        a.path("M 52 116 C 50 88 48 62 52 34", "none", p["cream"], 2.8)
        a.path("M 51 92 C 34 90 26 78 24 66 C 38 68 48 78 51 92 Z", p["sage"], p["ink"], 2.2)
        a.path("M 50 72 C 66 68 74 56 76 44 C 62 48 52 58 50 72 Z", p["sage"], p["ink"], 2.2)
        a.path("M 51 50 C 40 44 36 34 36 24 C 46 28 51 38 51 50 Z", p["paper"], p["ink"], 2.2)
        a.line(26, 128, 78, 128, p["cream"], 2.2, opacity=0.6)
        a.line(34, 136, 68, 136, p["cream"], 2.0, opacity=0.4)
        a.rect(36, -7, 34, 12, 2, p["coral"], p["ink"], 1.9, transform="rotate(-4 53 0)")

    # fox pointing at the shelf (flipped, so it faces left)
    fox(a, 1022, 348, 0.86, flip=True, pose="point")
    # small color chips on the ground near fox
    for i, col in enumerate(["coral", "saffron", "olive", "periwinkle"]):
        a.rect(902 + i * 22, 332, 16, 16, 5, p[col], "ink", 2.2)

    sparkles(a, [("star", 930, 128, 8, "saffron"), ("star", 116, 92, 7, "coral"), ("plus", 896, 84, 5, "olive"), ("dot", 1168, 190, 4, "periwinkle_deep"), ("plus", 58, 244, 5, "ink")])
    return a.render()


# ---------------------------------------------------------------------------
# SCENE 4 · CLOSING (fox waves at the finished page)
# ---------------------------------------------------------------------------

def scene_closing(theme: str) -> str:
    p = PALETTES[theme]
    a = Art(1000, 256, p, "The Refit Fox waves beside a finished, beautifully bound README browser card with a ribbon bookmark and approval seal. A stitched coral thread loops between them.")
    ground(a, 236, [(28, 140), (150, 320), (380, 620), (760, 972)])

    # looping thread
    a.path("M 262 220 C 340 238 404 190 470 160 C 528 134 566 158 612 164", "none", p["coral"], 3.0, dash="3 10")

    # browser card
    with a.g("translate(600 56) rotate(-2.5 140 88)"):
        a.rect(9, 10, 280, 176, 20, p["periwinkle"], "ink", 2.8)
        a.rect(0, 0, 280, 176, 20, p["paper"], "ink", 3.4)
        a.path("M 20 0 L 260 0 C 271 0 280 9 280 20 L 280 36 L 0 36 L 0 20 C 0 9 9 0 20 0 Z", p["paper2"], "ink", 2.8)
        a.line(0, 36, 280, 36, "ink", 2.5)
        for i, col in enumerate(["coral", "saffron", "olive"]):
            a.circle(20 + i * 14, 18, 4.6, p[col], p["ink"], 2.0)
        a.rect(66, 11, 150, 14, 7, p["paper"], p["detail"], 1.8)
        # hero block
        cid = a.uid("closehero")
        a.defs.append(f'<clipPath id="{cid}"><rect x="16" y="50" width="166" height="66" rx="10"/></clipPath>')
        a.rect(16, 50, 166, 66, 10, p["butter"], None)
        with a.g(extra=f'clip-path="url(#{cid})"'):
            a.circle(146, 74, 12, p["coral"], p["detail"], 2.2)
            a.path("M 4 118 C 36 88 62 88 88 102 C 104 88 126 90 144 104 C 160 94 178 96 196 116 L 196 120 L 4 120 Z", p["olive"], p["detail"], 2.2)
            a.star4(38, 66, 5.5, p["saffron"])
        a.rect(16, 50, 166, 66, 10, "none", p["ink"], 3.0)
        # mini sidebar in hero block?
        a.rect(194, 50, 70, 66, 10, p["sage"], p["ink"], 2.6)
        a.circle(229, 76, 13, p["paper"], p["ink"], 2.2)
        a.star4(229, 76, 7, p["olive"])
        a.line(208, 98, 250, 98, p["detail"], 2.2, opacity=0.5)
        # title + text lines
        a.rect(16, 126, 84, 9, 4.5, p["detail"], None)
        a.line(16, 144, 138, 144, p["detail"], 2.4, opacity=0.42)
        a.line(16, 153, 112, 153, p["detail"], 2.4, opacity=0.42)
        # badges
        for i, col in enumerate(["olive", "coral", "saffron"]):
            a.rect(166 + i * 34, 126, 28, 11, 5.5, p[col], p["ink"], 1.9)
        # bookmark ribbon
        a.path("M 58 0 L 78 0 L 78 40 L 68 31 L 58 40 Z", p["coral"], "ink", 2.6)
        # seal
        with a.g("translate(268 164) rotate(8)"):
            a.circle(0, 0, 23, p["olive"], "ink", 3.2)
            a.circle(0, 0, 15.5, "none", p["ink"], 1.8, opacity=0.4)
            a.path("M -8.5 0 L -2 6.5 L 9.5 -6.5", "none", p["cream"] if theme == "light" else "#17343C", 4.2)

    # fox waving
    fox(a, 184, 238, 0.82, pose="wave")
    sparkles(a, [("star", 352, 78, 8, "saffron"), ("star", 520, 64, 6, "coral"), ("plus", 478, 206, 5, "olive"), ("star", 944, 84, 8, "saffron"), ("dot", 510, 226, 4, "periwinkle_deep")])
    return a.render()


# ---------------------------------------------------------------------------
# TEMPLATE SCAFFOLDS (editorial starter assets)
# ---------------------------------------------------------------------------

def template_hero(theme: str) -> str:
    """Generic transparent editorial hero scaffold for templates/editorial/."""
    p = PALETTES[theme]
    a = Art(1200, 300, p, "Starter editorial hero scaffold: a plain sheet, the Refit Fox, a stitched coral thread and a styled browser card on a transparent canvas.")
    ground(a, 268, [(36, 200), (280, 500), (660, 900), (930, 1166)])
    # plain sheet
    with a.g("translate(84 74) rotate(-3 80 92)"):
        a.rect(8, 9, 164, 188, 13, p["card_shadow"], None)
        a.rect(0, 0, 164, 188, 13, p["paper"], "ink", 3.2)
        a.rect(20, 22, 70, 11, 5, p["detail"], None)
        a.line(20, 46, 142, 46, p["detail"], 2.2, opacity=0.4)
        lines(a, 20, 62, [112, 130, 92, 122, 80], fill=p["detail"], h=7, gap=16, opacity=0.42)
        a.path("M 62 0 L 76 0 L 76 34 L 69 27 L 62 34 Z", p["coral"], "ink", 2.4)
    # thread
    a.path("M 260 210 C 330 236 388 208 440 188 C 492 168 530 158 590 150", "none", p["coral"], 3.0, dash="3 10")
    # fox
    fox(a, 520, 258, 0.78, pose="wave")
    # browser card
    with a.g("translate(820 58) rotate(3 120 92)"):
        a.rect(9, 10, 242, 184, 18, p["periwinkle"], "ink", 2.8)
        a.rect(0, 0, 242, 184, 18, p["paper"], "ink", 3.3)
        a.path("M 18 0 L 224 0 C 234 0 242 8 242 18 L 242 34 L 0 34 L 0 18 C 0 8 8 0 18 0 Z", p["paper2"], "ink", 2.8)
        for i, col in enumerate(["coral", "saffron", "olive"]):
            a.circle(19 + i * 13, 17, 4.4, p[col], p["ink"], 1.9)
        a.rect(64, 10, 132, 13, 6.5, p["paper"], p["detail"], 1.8)
        a.rect(16, 48, 210, 70, 10, p["butter"], "ink", 2.8)
        a.circle(184, 72, 12, p["coral"], p["ink"], 2.2)
        a.path("M 16 114 C 46 88 74 86 100 100 C 118 86 142 88 160 102 C 178 92 194 94 226 114 Z", p["olive"], p["ink"], 2.2)
        a.rect(16, 130, 72, 8, 4, p["detail"], None)
        a.line(16, 148, 128, 148, p["detail"], 2.2, opacity=0.4)
        a.rect(16, 160, 64, 14, 7, p["olive"], p["ink"], 2.0)
    sparkles(a, [("star", 304, 82, 8, "saffron"), ("star", 686, 126, 7, "coral"), ("plus", 744, 220, 5, "olive"), ("star", 1130, 188, 7, "saffron")])
    return a.render()


def template_spot(theme: str) -> str:
    """Generic transparent spot illustration scaffold for templates/editorial/."""
    p = PALETTES[theme]
    a = Art(1200, 260, p, "Starter editorial spot scaffold: three text lines stay identical while a bookmark, a color swatch fan and an approval seal are added around them, with a coral thread and small sparkles.")
    ground(a, 228, [(60, 300), (380, 720), (820, 1140)])
    # before mini sheet
    with a.g("translate(126 42) rotate(-2 80 86)"):
        a.rect(0, 0, 164, 174, 14, p["paper"], "ink", 3.2)
        a.rect(20, 24, 66, 9, 4.5, p["detail"], None)
        lines(a, 20, 52, [120, 108, 126, 92], fill=p["detail"], h=7, gap=17, opacity=0.45)
    # arrow thread
    a.path("M 330 132 C 404 150 468 132 536 118", "none", p["coral"], 3.0, dash="3 9")
    a.path("M 526 108 L 540 117 L 524 124", "none", p["coral"], 3.0)
    # styled card
    with a.g("translate(570 38) rotate(2 110 86)"):
        a.rect(9, 10, 220, 176, 18, p["periwinkle"], "ink", 2.8)
        a.rect(0, 0, 220, 176, 18, p["paper"], "ink", 3.3)
        a.rect(16, 16, 188, 64, 10, p["butter"], "ink", 2.8)
        a.circle(166, 40, 12, p["coral"], p["ink"], 2.2)
        a.path("M 16 80 C 46 58 76 56 104 68 C 124 56 148 58 168 70 C 182 62 194 64 204 78 Z", p["olive"], p["ink"], 2.2)
        a.rect(16, 94, 54, 12, 6, p["olive"], p["ink"], 1.9)
        a.rect(76, 94, 44, 12, 6, p["coral"], p["ink"], 1.9)
        lines(a, 16, 122, [120, 104, 132, 86], fill=p["detail"], h=7, gap=14, opacity=0.6)
        a.path("M 156 0 L 172 0 L 172 36 L 164 28 L 156 36 Z", p["coral"], "ink", 2.4)
    # seal
    with a.g("translate(832 182) rotate(8)"):
        a.circle(0, 0, 25, p["olive"], "ink", 3.2)
        a.circle(0, 0, 17, "none", p["ink"], 1.8, opacity=0.4)
        a.path("M -9 0 L -3 7 L 10 -7", "none", p["cream"] if theme == "light" else "#17343C", 4.4)
    # swatch chips
    for i, col in enumerate(["coral", "saffron", "olive", "periwinkle"]):
        with a.g(f"translate({900 + i * 34} {118 + (i % 2) * 10}) rotate({-8 + i * 5})"):
            a.rect(-11, -30, 22, 60, 7, p[col], p["ink"], 2.6)
            a.circle(0, -17, 5.5, p["paper"], p["ink"], 1.8)
    sparkles(a, [("star", 470, 62, 8, "saffron"), ("star", 1074, 74, 7, "coral"), ("plus", 486, 198, 5, "olive"), ("dot", 1080, 196, 4, "periwinkle_deep")])
    return a.render()

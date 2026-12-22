"""Recurring motifs for the readme-refit README art: the Refit Fox, a bookbinder."""
from __future__ import annotations

from artlib import Art, n


def fox(art: Art, x: float, y: float, scale: float = 1.0, *, flip: bool = False,
        pose: str = "hold", tilt: float = 0.0, apron: bool = True,
        fur: str | None = None, sparkle: bool = True) -> None:
    """The Refit Fox — an editorial bookbinder in round glasses and a sage apron.

    Local origin: ground between the feet, facing slightly right.
    Bounds roughly x [-165, 110], y [-245, 14]. Poses: hold | wave | point | rest.
    """
    p = art.p
    ink, detail, paper, cream = p["ink"], p["detail"], p["paper"], p["cream"]
    body = fur or p["fur"]
    body_d = p["fur_dark"]
    sage, sage_d, teal = p["olive"], p["olive_deep"], p["teal"]
    gold, coral, peach, saffron = p["gold"], p["coral"], p["peach"], p["saffron"]

    sx = -scale if flip else scale
    tf = f"translate({n(x)} {n(y)}) rotate({n(tilt)}) scale({n(sx)} {n(scale)})"
    with art.g(tf):
        # --- tail (behind everything) --------------------------------------
        art.path("M -26 -88 C -72 -70 -120 -88 -146 -136 C -160 -162 -142 -186 -118 -168 C -110 -206 -68 -222 -44 -198 C -26 -180 -18 -150 -22 -118 Z",
                 body, "ink", 3.4)
        art.path("M -118 -168 C -110 -206 -68 -222 -44 -198 C -54 -190 -60 -176 -60 -160 C -82 -172 -100 -172 -118 -168 Z",
                 cream, "ink", 3.0)
        art.path("M -98 -104 C -116 -120 -128 -136 -134 -150", "none", "detail", 2.0, opacity=0.32)

        # --- back arm (on hip) for hold/wave/point -------------------------
        if pose in ("hold", "wave", "point"):
            art.path("M -26 -100 C -44 -92 -54 -78 -52 -66", "none", "ink", 18.0)
            art.path("M -26 -100 C -44 -92 -54 -78 -52 -66", "none", body, 11.0)
            art.circle(-52, -64, 8.5, teal, "ink", 2.8)

        # --- body ----------------------------------------------------------
        art.path("M -42 -112 C -56 -78 -48 -36 -24 -16 L 26 -16 C 52 -36 58 -80 38 -112 C 20 -134 -24 -134 -42 -112 Z",
                 body, "ink", 3.4)
        art.path("M -22 -106 C -38 -82 -34 -50 -14 -24 L 22 -24 C 42 -48 44 -82 28 -106 C 12 -118 -8 -116 -22 -106 Z",
                 cream, None, 0)

        # --- feet / little teal boots --------------------------------------
        art.path("M -34 -22 C -42 -14 -40 -2 -28 0 L -4 0 C 4 0 4 -10 -4 -12 L -14 -14 L -12 -22 Z", teal, "ink", 3.0)
        art.path("M 6 -22 L 8 -14 L 18 -12 C 26 -10 26 0 18 0 L 44 0 C 54 0 54 -10 46 -14 L 32 -22 Z", teal, "ink", 3.0)
        art.path("M -26 -6 L -8 -6 M 18 -6 L 38 -6", "none", "ink", 1.8, opacity=0.35)

        # --- apron ---------------------------------------------------------
        if apron:
            art.path("M -20 -98 L -12 -122", "none", "ink", 8.5)
            art.path("M -20 -98 L -12 -122", "none", sage, 4.8)
            art.path("M 22 -98 L 14 -122", "none", "ink", 8.5)
            art.path("M 22 -98 L 14 -122", "none", sage, 4.8)
            art.path("M -26 -98 L 28 -98 L 36 -46 C 22 -32 -22 -30 -38 -44 Z", sage, "ink", 3.0)
            art.path("M -10 -72 L 14 -72 L 16 -50 L -12 -50 Z", cream, "ink", 2.3)
            # pencil in pocket
            art.path("M 4 -72 L 8 -90", "none", "ink", 6.5)
            art.path("M 4 -72 L 8 -90", "none", saffron, 3.4)
            art.circle(8.3, -92, 2.6, coral, "ink", 1.8)
            # waist tie
            art.path("M 32 -58 C 44 -66 54 -60 56 -52 C 46 -48 38 -50 32 -54", sage_d, "ink", 2.6)
            art.circle(32, -58, 5.0, sage, "ink", 2.4)

        # --- pencil tucked behind right ear --------------------------------
        with art.g("translate(58 -190) rotate(28)"):
            art.path("M -5 0 L 5 0 L 4 -36 L -4 -36 Z", saffron, "ink", 2.8)
            art.path("M -4 -36 L 0 -48 L 4 -36 Z", paper, "ink", 2.6)
            art.path("M 0 -43 L 0 -48 L 2.2 -41 Z", detail, None)
            art.rect(-6, 0, 12, 9, 3.2, coral, "ink", 2.6)

        # --- ears (behind head) -------------------------------------------
        art.path("M -36 -184 C -52 -202 -58 -222 -50 -232 C -32 -226 -18 -210 -10 -196 Z", body, "ink", 3.4)
        art.path("M -38 -190 C -46 -204 -48 -216 -45 -223 C -34 -217 -25 -207 -18 -198 Z", peach, None, 0)
        art.path("M 28 -198 C 42 -214 56 -226 70 -228 C 70 -214 66 -194 56 -178 Z", body, "ink", 3.4)
        art.path("M 37 -195 C 47 -208 57 -216 64 -220 C 63 -208 60 -196 53 -186 Z", peach, None, 0)

        # --- head ----------------------------------------------------------
        art.path("M -34 -178 C -22 -198 2 -206 22 -204 C 46 -202 64 -186 66 -164 C 68 -142 56 -122 38 -112 C 26 -105 12 -102 2 -102 C -14 -104 -34 -114 -46 -132 C -58 -150 -54 -168 -34 -178 Z",
                 body, "ink", 3.4)
        # cheek tufts
        art.path("M -44 -136 L -64 -128 L -44 -118 Z", body, "ink", 3.0)
        art.path("M 60 -146 L 78 -138 L 58 -124 Z", body, "ink", 3.0)
        # cream muzzle
        art.path("M -28 -150 C -12 -146 2 -152 10 -154 C 22 -152 34 -146 48 -148 C 60 -136 56 -122 42 -112 C 28 -104 14 -102 4 -102 C -12 -104 -32 -114 -42 -130 C -46 -140 -40 -148 -28 -150 Z",
                 cream, None, 0)
        art.path("M -38 -136 q -8 2 -12 6 M 54 -138 q 8 2 12 6", "none", "detail", 2.0, opacity=0.4)

        # blush + whisker dots
        art.ellipse(-31, -139, 8.5, 4.8, peach, None, 0, opacity=0.9)
        art.ellipse(50, -140, 8.5, 4.8, peach, None, 0, opacity=0.9)
        art.dots([(-33, -126), (-25, -122), (-36, -121), (44, -124), (52, -122), (48, -130)], 1.8, detail)

        # eyes
        art.ellipse(-18, -172, 5.0, 6.2, detail, None, 0)
        art.ellipse(38, -172, 5.0, 6.2, detail, None, 0)
        art.circle(-16.2, -174.2, 1.7, "#FFFFFF")
        art.circle(39.8, -174.2, 1.7, "#FFFFFF")

        # round glasses
        art.circle(-18, -172, 18.5, p["glass"], None, 0, opacity=0.22)
        art.circle(38, -172, 18.5, p["glass"], None, 0, opacity=0.22)
        art.circle(-18, -172, 18.5, "none", gold, 3.3)
        art.circle(38, -172, 18.5, "none", gold, 3.3)
        art.path("M 0.5 -174 C 4 -181 16 -181 19.5 -174", "none", gold, 3.0)
        art.path("M -36.5 -172 L -54 -166", "none", gold, 3.0)

        # nose + mouth
        art.path("M 2 -143 C 6 -147 14 -147 18 -143 C 18 -137 13 -133 10 -132 C 7 -133 2 -137 2 -143 Z", detail, None, 0)
        art.circle(7.5, -142.5, 1.5, paper)
        art.path("M 10 -132 C 10 -124 5 -120 0 -124 M 10 -132 C 10 -124 15 -120 20 -124", "none", ink, 2.6)
        # tiny brow accents
        art.path("M -26 -196 q 6 -3 11 0 M 32 -196 q 6 -3 11 0", "none", "ink", 2.0, opacity=0.45)

        # --- front arm + pose prop ----------------------------------------
        if pose == "wave":
            art.path("M 32 -100 C 50 -106 60 -122 62 -136", "none", "ink", 18.0)
            art.path("M 32 -100 C 50 -106 60 -122 62 -136", "none", body, 11.0)
            art.circle(64, -139, 8.2, cream, "ink", 2.8)
            art.path("M 16 -104 C 28 -110 42 -118 52 -128", "none", "ink", 1.8, opacity=0.0)
        elif pose == "point":
            art.path("M 32 -100 C 52 -104 70 -108 86 -112", "none", "ink", 18.0)
            art.path("M 32 -100 C 52 -104 70 -108 86 -112", "none", body, 11.0)
            art.circle(90, -113, 8.2, cream, "ink", 2.8)
        elif pose == "rest":
            art.path("M 32 -100 C 48 -94 58 -80 56 -68", "none", "ink", 18.0)
            art.path("M 32 -100 C 48 -94 58 -80 56 -68", "none", body, 11.0)
            art.circle(56, -65, 8.2, teal, "ink", 2.8)
        else:  # hold — a coral bookmark ribbon
            art.path("M 32 -100 C 52 -94 64 -84 70 -76", "none", "ink", 18.0)
            art.path("M 32 -100 C 52 -94 64 -84 70 -76", "none", body, 11.0)
            # bookmark
            art.path("M 61 -82 L 85 -88 L 90 -44 L 80 -52 L 73 -42 Z", coral, "ink", 3.0)
            art.star4(76, -68, 5.5, cream)
            art.circle(72, -76, 8.4, cream, "ink", 2.8)

        # spark / motion ticks
        if sparkle:
            art.star4(92, -166, 7, gold)
            art.plus(84, -206, 4.5, ink, 2.0)

        # broken ground stroke
        art.path("M -66 10 C -22 16 42 16 88 10", "none", "ink", 2.2, opacity=0.28)

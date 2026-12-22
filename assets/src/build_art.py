#!/usr/bin/env python3
"""Build the adaptive README art and editorial starter SVGs for readme-refit.

Usage:
    python3 assets/src/build_art.py --fonts assets/src/fonts

Fonts (all SIL OFL 1.1, not committed): Fraunces-Display.ttf, Fraunces-Display-Italic.ttf,
Inter-VF.ttf, JetBrainsMono-VF.ttf. All lettering is outlined to paths: zero live text nodes.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from artlib import Outliner
from scenes import hero, scene_atlas, scene_closing, scene_pipeline, scene_refit, template_hero, template_spot

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT.parent
REPO = ASSETS.parent


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fonts", default=str(ROOT / "fonts"))
    args = ap.parse_args()
    fdir = Path(args.fonts)
    required = ["Fraunces-Display.ttf", "Fraunces-Display-Italic.ttf", "Inter-VF.ttf"]
    missing = [f for f in required if not (fdir / f).exists()]
    if missing:
        raise SystemExit(f"Missing fonts in {fdir}: {', '.join(missing)}")
    fonts = {
        "disp": Outliner(fdir / "Fraunces-Display.ttf"),
        "ital": Outliner(fdir / "Fraunces-Display-Italic.ttf"),
        "inter": Outliner(fdir / "Inter-VF.ttf", wght=590),
    }
    builders = {
        "banner": lambda th: hero(th, fonts),
        "refit": lambda th: scene_refit(th, fonts["inter"]),
        "pipeline": lambda th: scene_pipeline(th, fonts["disp"]),
        "atlas": lambda th: scene_atlas(th, fonts["disp"]),
        "closing": scene_closing,
    }
    for name, fn in builders.items():
        for theme, suffix in (("light", ".svg"), ("dark", "-dark.svg")):
            out = ASSETS / f"{name}{suffix}"
            svg = fn(theme)
            out.write_text(svg, encoding="utf-8")
            print(f"wrote {out.relative_to(REPO)}  ({len(svg):,} bytes)")
    # starter scaffolds shipped inside templates/editorial/
    tdir = REPO / "templates" / "editorial"
    tpl = {
        "svg-hero.template.svg": lambda th: template_hero(th),
        "svg-spot.template.svg": lambda th: template_spot(th),
    }
    for fname, fn in tpl.items():
        for theme, suffix in (("light", ""), ("dark", "-dark")):
            stem = fname[:-4]
            out = tdir / f"{stem}{suffix}.svg"
            svg = fn(theme)
            out.write_text(svg, encoding="utf-8")
            print(f"wrote {out.relative_to(REPO)}  ({len(svg):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""svg_check.py — static QA for README SVG assets.

Checks: valid XML, no live text nodes or font attributes, no scripts/foreignObject,
no remote images/fonts, unique ids, viewBox, accessible title, size budgets,
light/dark pairs (name.svg + name-dark.svg) and the transparent-canvas rule:
every generated asset (hero included) must keep its canvas transparent — a
full-canvas opaque background rect is an error. Stdlib only.

Usage:
    python3 scripts/svg_check.py assets templates/editorial
    python3 scripts/svg_check.py assets/banner.svg --budget-hero 180
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SVG_NS = "{http://www.w3.org/2000/svg}"
XLINK_NS = "{http://www.w3.org/1999/xlink}"


def local(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def check_file(path: Path, hero_kb: float, spot_kb: float) -> dict:
    res = {"file": str(path), "errors": [], "warnings": [], "info": {}}
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as e:
        res["errors"].append(f"cannot read: {e}")
        return res
    size_kb = len(raw.encode("utf-8")) / 1024.0
    res["info"]["size_kb"] = round(size_kb, 1)
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as e:
        res["errors"].append(f"XML parse error: {e}")
        return res
    if local(root.tag) != "svg":
        res["errors"].append("root element is not <svg>")
    if not root.get("viewBox"):
        res["warnings"].append("missing viewBox (scaling may break in GitHub)")
    res["info"]["viewBox"] = root.get("viewBox", "")
    vb = [float(x) for x in re.split(r"[ ,]+", root.get("viewBox", "0 0 1200 300").strip()) if re.match(r"^-?\d+(\.\d+)?$", x)]
    vw, vh = (vb[2], vb[3]) if len(vb) == 4 else (0.0, 0.0)

    is_dark = path.stem.endswith("-dark")
    base_name = path.name.replace("-dark.svg", ".svg")
    is_hero = base_name.lower().startswith(("banner", "hero", "cover"))
    budget = hero_kb if is_hero else spot_kb
    if size_kb > budget:
        res["warnings"].append(f"{size_kb:.1f} KB exceeds {budget:.0f} KB budget for {'hero' if is_hero else 'spot'} SVG")

    tag_counts: dict[str, int] = {}
    ids: list[str] = []
    has_title = False
    has_background_rect = False
    for el in root.iter():
        name = local(el.tag)
        tag_counts[name] = tag_counts.get(name, 0) + 1
        if name == "text":
            res["errors"].append("live <text> node found — convert type to outlined paths")
        if name == "tspan":
            res["errors"].append("live <tspan> node found")
        if name in ("script", "foreignObject", "iframe", "audio", "video"):
            res["errors"].append(f"disallowed element <{name}>")
        if name == "title" and (el.text or "").strip():
            has_title = True
        for k, v in el.attrib.items():
            lk = local(k)
            if lk == "font-family":
                res["errors"].append("font-family attribute found — outline the type")
            if lk in ("href", "src") and re.match(r"^(https?:)?//", v.strip()):
                res["errors"].append(f"remote resource reference: {v[:80]}")
            if lk == "style" and re.search(r"@import|url\(\s*['\"]?https?://", v):
                res["errors"].append("external @import/url in style attribute")
            if lk == "id":
                ids.append(v)
        if name == "style" and el.text and re.search(r"@import|url\(\s*['\"]?https?://", el.text):
            res["errors"].append("external @import/url in <style>")
        if name == "rect" and vw and vh:
            try:
                x = float(el.get("x", "0")); y = float(el.get("y", "0"))
                w = float(el.get("width", "0")); h = float(el.get("height", "0"))
                fill = (el.get("fill") or "").strip().lower()
                if w >= vw * 0.98 and h >= vh * 0.98 and abs(x) < 2 and abs(y) < 2 and fill not in ("", "none", "transparent"):
                    has_background_rect = True
            except ValueError:
                pass
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        res["errors"].append("duplicate ids: " + ", ".join(dup[:6]))
    if not has_title and (root.get("aria-label") or "").strip() == "":
        res["warnings"].append("no <title> or aria-label (accessibility)")
    if has_background_rect:
        res["errors"].append("opaque full-canvas background rect — generated assets must use a transparent canvas (inset cards/panels, leave transparent margins on all four sides)")
    res["info"].update({"elements": sum(tag_counts.values()), "has_background_rect": has_background_rect, "ids": len(ids)})
    if not is_dark and base_name.lower().startswith(("banner", "hero")):
        pass
    # dark pair expectation: any non -dark svg under assets/ or templates/editorial/ should have -dark sibling
    if not is_dark and ".template." not in path.name and ("/assets/" in str(path).replace("\\", "/") or "editorial" in str(path).replace("\\", "/")):
        sibling = path.with_name(path.stem + "-dark.svg")
        if not sibling.exists():
            res["warnings"].append(f"no dark pair found ({sibling.name})")
    return res


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", default=["assets"], help="SVG files or directories (default: assets)")
    ap.add_argument("--budget-hero", type=float, default=180.0)
    ap.add_argument("--budget-spot", type=float, default=60.0)
    ap.add_argument("--json", dest="json_out")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)
    files: list[Path] = []
    for a in args.paths or ["assets"]:
        p = Path(a)
        if p.is_dir():
            files += sorted(p.rglob("*.svg"))
        elif p.is_file():
            files.append(p)
        else:
            print(f"skip missing path: {p}", file=sys.stderr)
    files = sorted(set(files))
    if not files:
        print("no SVG files found", file=sys.stderr)
        return 2
    results = [check_file(f, args.budget_hero, args.budget_spot) for f in files]
    errors = sum(len(r["errors"]) for r in results)
    warnings = sum(len(r["warnings"]) for r in results)
    if not args.quiet:
        for r in results:
            status = "FAIL" if r["errors"] else ("WARN" if r["warnings"] else "PASS")
            print(f"{status:4s} {r['file']}  ({r['info'].get('size_kb', '?')} KB, {r['info'].get('elements', 0)} elements)")
            for e in r["errors"]:
                print(f"       error: {e}")
            for w in r["warnings"]:
                print(f"       warn:  {w}")
        print(f"SVG CHECK: {len(results)} files · {errors} error(s) · {warnings} warning(s)")
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())

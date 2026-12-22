#!/usr/bin/env python3
"""Build the self-contained readme-refit project page.

    python3 site/src/build_site.py            # write site/index.html
    python3 site/src/build_site.py --check    # verify site/index.html matches a rebuild

Inputs
    site/src/style.css   page CSS (paper / ink / terracotta / sage tokens)
    site/src/body.html   page markup with {{ART:name}} placeholders
    site/src/app.js      theme toggle, motion pause, copy buttons, tabs, atlas explorer
    assets/*.svg         inline light + dark illustration pairs (Refit Fox bindery)
    references/illustration-atlas.md   80 art directions -> {{ATLAS_JSON}}

Everything is inlined: the built page makes no external requests except links.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
ROOT = SITE.parent

SITE_URL = "https://ktommy-star.github.io/readme-refit/"
OG_IMAGE = SITE_URL + "og-cover.png"
TITLE = "readme-refit — 给已有 GitHub 仓库的 README 重新装帧 · Agent Skill"
DESCRIPTION = ("给已有 GitHub 仓库的 README 重新装帧：原文、链接、代码、数字、截图一个不少、一个不改，"
               "只重新排版、加目录、补 alt、加浅/深自适应 SVG 插画与少量真实徽章。"
               "9 份手册、80 种 README 视觉方向、5 个标准库脚本、15 份模板。")

# placeholder -> (light svg, dark svg) relative to repo root
ART = {
    "hero": ("assets/banner.svg", "assets/banner-dark.svg"),
    "atelier": ("assets/refit.svg", "assets/refit-dark.svg"),
    "pipeline": ("assets/pipeline.svg", "assets/pipeline-dark.svg"),
    "atlas": ("assets/atlas.svg", "assets/atlas-dark.svg"),
    "closing": ("assets/closing.svg", "assets/closing-dark.svg"),
    "logo": ("assets/tomphie.png", "assets/tomphie-dark.png"),
    "mark": ("assets/tomphie-icon.png", "assets/tomphie-icon-dark.png"),
}


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def strip_xml_decl(svg: str) -> str:
    return re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", svg).strip()


def art_block(name: str) -> str:
    light, dark = ART[name]
    if light.endswith(".png"):
        l_b64 = base64.b64encode((ROOT / light).read_bytes()).decode("ascii")
        d_b64 = base64.b64encode((ROOT / dark).read_bytes()).decode("ascii")
        img = '<img src="data:image/png;base64,{}" alt="Tomphie" style="display:block;width:100%;height:auto">'
        return (f'<span class="art only-light">{img.format(l_b64)}</span>'
                f'<span class="art only-dark">{img.format(d_b64)}</span>')
    l_svg = strip_xml_decl(read(ROOT / light))
    d_svg = strip_xml_decl(read(ROOT / dark))
    return (f'<span class="art only-light">{l_svg}</span>'
            f'<span class="art only-dark">{d_svg}</span>')


def first_sentence(text: str, limit: int = 64) -> str:
    cut = text.find("。")
    s = text[: cut + 1] if 0 <= cut < limit * 2 else text
    if len(s) > limit:
        s = s[:limit].rstrip("，、； ") + "…"
    return s


def parse_atlas() -> list[dict]:
    """Parse references/illustration-atlas.md into 10 families x 8 directions."""
    text = read(ROOT / "references" / "illustration-atlas.md")
    fams = re.findall(r"^## ([A-J]) · (.+?)（(.+?)）\s*$", text, re.M)
    rows = re.findall(
        r"^\| ([A-J]\d\d) \| \*\*(.+?)\*\* — (.+?) \| (.+?) \| (.+?) \|\s*$", text, re.M
    )
    if len(fams) != 10 or len(rows) != 80:
        raise SystemExit(f"atlas parse error: {len(fams)} families, {len(rows)} rows")
    by_letter: dict[str, list[dict]] = {}
    for rid, title, recipe, ref, fit in rows:
        m = re.match(r"^(.+?)（(.+?)）$", title)
        en, zh = (m.group(1), m.group(2)) if m else (title, title)
        best, _, boundary = fit.partition("边界：")
        by_letter.setdefault(rid[0], []).append({
            "id": rid,
            "en": en,
            "zh": zh,
            "gist": first_sentence(recipe),
            "ref": ref,
            "best": best.strip(),
            "boundary": boundary.strip(),
        })
    out = []
    for letter, en, zh in fams:
        items = by_letter.get(letter, [])
        if len(items) != 8:
            raise SystemExit(f"atlas family {letter} has {len(items)} items")
        out.append({"letter": letter, "en": en, "zh": zh, "items": items})
    return out


def build() -> str:
    body = read(HERE / "body.html")
    css = read(HERE / "style.css")
    js = read(HERE / "app.js")

    def repl(m: re.Match) -> str:
        name = m.group(1)
        if name not in ART:
            raise SystemExit(f"unknown art placeholder: {name}")
        return art_block(name)

    body = re.sub(r"\{\{ART:([a-z]+)\}\}", repl, body)
    if "{{ART:" in body:
        raise SystemExit("unresolved art placeholder")

    atlas_json = json.dumps(parse_atlas(), ensure_ascii=False).replace("</", "<\\/")
    if "{{ATLAS_JSON}}" not in body:
        raise SystemExit("missing {{ATLAS_JSON}} placeholder")
    body = body.replace("{{ATLAS_JSON}}", atlas_json)
    if re.search(r"\{\{[A-Z_]+}}", body):
        raise SystemExit("unresolved placeholder")

    favicon = base64.b64encode((ROOT / "assets/tomphie-icon.png").read_bytes()).decode("ascii")
    head = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<meta name="description" content="{DESCRIPTION}">
<link rel="canonical" href="{SITE_URL}">
<meta name="theme-color" content="#FFF9EF" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#13252B" media="(prefers-color-scheme: dark)">
<link rel="icon" type="image/png" href="data:image/png;base64,{favicon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="readme-refit">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{DESCRIPTION}">
<meta property="og:url" content="{SITE_URL}">
<meta property="og:image" content="{OG_IMAGE}">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta property="og:locale" content="zh_CN">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{TITLE}">
<meta name="twitter:description" content="{DESCRIPTION}">
<meta name="twitter:image" content="{OG_IMAGE}">
<meta name="citation_title" content="readme-refit: keep the copy, lift the page — a README refit skill for existing GitHub repositories">
<meta name="citation_author" content="KTommy-star">
<meta name="citation_publication_date" content="2026/12/21">
<meta name="citation_abstract_html_url" content="{SITE_URL}">
<meta name="citation_keywords" content="agent skill; README; content lock; documentation; illustration; GitHub">
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"SoftwareApplication","name":"readme-refit","applicationCategory":"DeveloperApplication","operatingSystem":"macOS, Linux, Windows","softwareVersion":"1.0.1","license":"https://opensource.org/licenses/MIT","codeRepository":"https://github.com/KTommy-star/readme-refit","url":"{SITE_URL}","description":"{DESCRIPTION}","author":{{"@type":"Person","name":"KTommy-star","url":"https://github.com/KTommy-star"}}}}
</script>
<script>(function(){{try{{var t=localStorage.getItem('rrf-theme');if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t);}}catch(e){{}}}})();document.documentElement.classList.add('js');</script>
<style>
{css}
</style>
</head>
<body>
{body}
<script>
{js}
</script>
</body>
</html>
"""
    return head


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="verify site/index.html matches a rebuild")
    args = ap.parse_args()
    out = build()
    target = SITE / "index.html"
    size_kb = len(out.encode("utf-8")) / 1024
    digest = hashlib.md5(out.encode("utf-8")).hexdigest()[:10]
    if args.check:
        if not target.exists() or target.read_text(encoding="utf-8") != out:
            print("DRIFT  site/index.html")
            return 1
        print(f"site/index.html  {size_kb:.1f} KB  md5 {digest}  SITE CHECK OK")
        return 0
    target.write_text(out, encoding="utf-8")
    print(f"site/index.html  {size_kb:.1f} KB  md5 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""check_readme.py — static README quality audit and 100-point score (offline, stdlib only).

Complements readme_inventory.py:
  inventory  = "did we keep the existing copy?" (content lock)
  check_readme = "is the README clear, complete, accessible and well presented?"

Usage:
    python3 scripts/check_readme.py README.md
    python3 scripts/check_readme.py README.md --type cli --json report.json
    python3 scripts/check_readme.py README.md --min-score 75

Exit code 1 if any FAIL is found or score < --min-score; 0 otherwise.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from readme_inventory import extract, MD_IMAGE_RE, HTML_IMG_RE, HTML_SOURCE_RE, attrs, FENCE_RE, HEADING_RE  # noqa: E402

SECTION_PATTERNS = {
    "install": re.compile(r"(install|quick\s*start|getting\s*started|setup|set\s*up|安装|快速开始|上手)", re.I),
    "usage": re.compile(r"(usage|example|demo|how\s+to\s+use|run|quick\s*usage|用法|示例|使用|运行)", re.I),
    "license": re.compile(r"(license|licence|许可|协议)", re.I),
    "contrib": re.compile(r"(contribut|citation|cite|引用|贡献)", re.I),
    "api": re.compile(r"(api|reference|configuration|config|options|cli|commands|参数|配置)", re.I),
    "toc": re.compile(r"(contents|table\s+of\s+contents|目录|导航)", re.I),
}
RESOURCE_RE = re.compile(r"(https?://|mailto:)", re.I)
BADGE_HOST_RE = re.compile(r"(img\.shields\.io|shields\.io|badgen\.net|badge\.fury\.io|codecov\.io/gh| badges\.)", re.I)
TODO_RE = re.compile(r"(TODO|TBD|FIXME|lorem ipsum|coming soon)", re.I)
HTML_HEADING_RE = re.compile(r"^\s*<h([1-6])\b[^>]*>(.*?)</h\1>\s*$", re.I)


def slugify(text: str) -> str:
    """Approximate GitHub heading slug: lowercase, drop punctuation, spaces -> hyphens."""
    s = text.strip().lower()
    s = re.sub(r"`([^`]*)`", r"\1", s)
    s = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    out = []
    for ch in s:
        if ch in ("-", "_"):
            out.append(ch)
        elif ch.isspace():
            out.append(" ")
        elif ch.isalnum():
            out.append(ch)
        else:
            cat = unicodedata.category(ch)
            if cat.startswith("L") or cat.startswith("N") or cat.startswith("M"):
                out.append(ch)
    return "".join(out).replace(" ", "-")


def parse_headings(text: str) -> list[dict]:
    heads = []
    in_fence = None
    for no, line in enumerate(text.splitlines(), 1):
        m = FENCE_RE.match(line)
        if m:
            f = m.group(1)
            if in_fence is None:
                in_fence = f
            elif f[0] == in_fence[0] and len(f) >= len(in_fence):
                in_fence = None
            continue
        if in_fence is not None:
            continue
        h = HEADING_RE.match(line)
        if h and not line.lstrip().startswith("#!"):
            lvl = len(h.group(1))
            title = re.sub(r"\s+#+\s*$", "", h.group(2)).strip()
            heads.append({"level": lvl, "text": title, "line": no, "slug": slugify(title)})
            continue
        hm = HTML_HEADING_RE.match(line)
        if hm:
            lvl = int(hm.group(1))
            title = visible_text(hm.group(2))
            if title:
                heads.append({"level": lvl, "text": title, "line": no, "slug": slugify(title)})
    return heads


def visible_text(fragment: str) -> str:
    """Strip tags/comments/entities to the text a reader actually sees."""
    s = re.sub(r"<!--.*?-->", " ", fragment, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"&[a-zA-Z][a-zA-Z0-9]+;|&#\d+;|&#x[0-9a-fA-F]+;", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("readme")
    ap.add_argument("--type", default="generic", choices=["generic", "library", "cli", "app", "dataset", "model", "research", "skill"])
    ap.add_argument("--json", dest="json_out")
    ap.add_argument("--min-score", type=float, default=0.0)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)
    path = Path(args.readme)
    if not path.exists():
        print(f"error: no such README: {path}", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.replace("\r\n", "\n").split("\n")
    inventory = extract(text)
    heads = parse_headings(text)
    h1 = [h for h in heads if h["level"] == 1]
    h2 = [h for h in heads if h["level"] == 2]
    heading_text = " \n ".join(h["text"] for h in heads)
    has_section = {k: bool(rx.search(heading_text)) for k, rx in SECTION_PATTERNS.items()}

    findings: list[dict] = []
    def add(level: str, code: str, msg: str) -> None:
        findings.append({"level": level, "code": code, "msg": msg})
    def ok(cond: bool, code: str, good: str, bad: str, level: str = "WARN") -> bool:
        if cond:
            add("PASS", code, good)
        else:
            add(level, code, bad)
        return bool(cond)

    # ---------- content stats ----------
    n_lines = len(lines)
    code_blocks = [b for b in inventory["blocks"] if b["kind"] == "code"]
    code_langs = [b for b in code_blocks if b.get("lang")]
    images_all = inventory["images"]
    content_images = [im for im in images_all if im["via"] != "source"]
    source_images = [im for im in images_all if im["via"] == "source"]
    badges = [im for im in content_images if BADGE_HOST_RE.search(im["src"])]
    non_badge_images = [im for im in content_images if not BADGE_HOST_RE.search(im["src"])]
    first_h2_line = min([h["line"] for h in h2], default=n_lines + 1)
    top_block = text.split("\n## ", 1)[0]
    top_lines = top_block.splitlines()

    # ---------- checks ----------
    # Clarity / first screen
    ok(len(h1) == 1, "H1", "one H1 title", f"expected exactly 1 H1, found {len(h1)}" + (" (image masthead only? add a Markdown H1 or keep H1 text for GitHub search)" if len(h1) == 0 else ""), "WARN" if len(h1) == 0 else "WARN")
    def is_readable_line(raw: str) -> bool:
        if not raw.strip() or raw.lstrip().startswith(("#", "|", "```")):
            return False
        plain = re.sub(r"[#>*`_\-\[\]()!]", "", visible_text(raw)).strip() if "<" in raw else re.sub(r"[#>*`_\-\[\]()!]", "", raw).strip()
        return 30 <= len(plain) <= 400

    description_near_top = any(is_readable_line(l) for l in top_lines[:35])
    ok(description_near_top, "TAGLINE", "a readable description appears near the top", "no clear description paragraph in the first 35 lines", "WARN")
    quickstart_early = has_section["install"] and any(h["line"] <= max(90, int(n_lines * 0.55)) for h in heads if SECTION_PATTERNS["install"].search(h["text"]))
    ok(quickstart_early, "QUICKSTART_POS", "install / quickstart section appears in the first half", "install / quickstart is missing or buried below the first half (visuals may be crowding it)", "WARN")
    visual_early = bool(re.search(r"<img|<picture|!\[", "\n".join(top_lines[:75]), re.I))
    ok(visual_early, "FIRST_VISUAL", "a visual or badge/hero appears in the first screen", "no visual in the first 75 lines (optional: small hero or badges can help scanning)", "WARN")
    ok(len(h1[0]["text"]) <= 80 if h1 else True, "H1_LEN", "H1 length is scannable", "H1 is longer than 80 characters")

    # Structure / navigation
    ok(len(h2) >= 3, "SECTIONS", f"{len(h2)} H2 sections found", f"only {len(h2)} H2 section(s); readers cannot scan the README", "WARN")
    top_nav_links = sum(len(re.findall(r"\]\(#|href=[\"']#", l)) for l in top_lines)
    ok(has_section["toc"] or top_nav_links >= 2,
       "NAV", "navigation / table of contents or jump links present", "no table of contents or top jump links (useful beyond ~80 lines)", "WARN")
    skipped = []
    prev = 0
    for h in heads:
        if prev and h["level"] > prev + 1:
            skipped.append(f"{h['text']} (H{prev}->H{h['level']})")
        prev = h["level"]
    ok(not skipped, "HEADING_SKIP", "heading levels do not skip", "skipped heading levels: " + "; ".join(skipped[:4]), "WARN")
    dup_heads = sorted({h["text"] for h in heads if [x["text"] for x in heads].count(h["text"]) > 1})
    ok(not dup_heads, "DUP_HEADINGS", "heading titles are unique", "duplicate heading titles: " + "; ".join(dup_heads[:4]), "WARN")
    # local anchors
    anchor_ids = {h["slug"] for h in heads}
    for m in re.finditer(r"""<a\b[^>]*(?:name|id)=["']([^"']+)["']""", text, re.I):
        anchor_ids.add(m.group(1)); anchor_ids.add("user-content-" + m.group(1))
    local_links_bad, local_assets_bad = [], []
    for l in inventory["links"]:
        url = l["url"].strip()
        if not url or RESOURCE_RE.match(url) or url.startswith(("tel:", "data:")):
            continue
        if url.startswith("#"):
            if url[1:] and url[1:] not in anchor_ids:
                local_links_bad.append(url)
            continue
        target = url.split("#", 1)[0].split("?", 1)[0]
        if not target or any(t in target for t in ("{{", "<", "...")):
            continue
        if not (path.parent / target.lstrip("/")).exists():
            local_links_bad.append(url)
    for im in images_all:
        src = im["src"].strip()
        if RESOURCE_RE.match(src) or src.startswith("data:"):
            continue
        target = src.split("#", 1)[0].split("?", 1)[0]
        if not target or any(t in target for t in ("{{", "<", "...")):
            continue
        if not (path.parent / target.lstrip("/")).exists():
            local_assets_bad.append(src)
    ok(not local_links_bad, "LOCAL_LINKS", "all local links and anchors resolve", "missing local links/anchors: " + ", ".join(local_links_bad[:6]), "FAIL")
    ok(not local_assets_bad, "LOCAL_ASSETS", "all relative image assets exist", "missing image assets: " + ", ".join(sorted(set(local_assets_bad))[:6]), "FAIL")

    # Quickstart & usage
    ok(has_section["install"], "INSTALL", "install / quickstart section present", "no install / quickstart section found", "WARN")
    ok(len(code_blocks) >= 2, "CODE_BLOCKS", f"{len(code_blocks)} code blocks give copy-paste paths", f"only {len(code_blocks)} code block(s); add minimal runnable examples", "WARN")
    lang_ratio = (len(code_langs) / len(code_blocks)) if code_blocks else 0
    ok(not code_blocks or lang_ratio >= 0.5, "CODE_LANG", "most code fences declare a language", f"only {lang_ratio:.0%} of code fences have a language hint", "WARN")
    ok(has_section["usage"], "USAGE", "usage / examples section present", "no usage / examples section found", "WARN")
    ok(has_section["api"] or len(code_blocks) >= 4, "DETAIL", "configuration / API / more examples covered", "little follow-up detail after quickstart (config, options or more examples)", "WARN")

    # Visual craft & media
    has_visual = bool(non_badge_images or re.search(r"<video|<iframe|<picture", text, re.I))
    ok(has_visual, "MEDIA", f"{len(non_badge_images)} content image(s) / media present", "no screenshot, diagram or editorial illustration (visual proof is optional but powerful)", "WARN")
    alt_missing = [im["src"] for im in content_images if not BADGE_HOST_RE.search(im["src"]) and not (im.get("alt") or "").strip()]
    ok(not alt_missing, "ALT", "all content images have alt text", f"{len(alt_missing)} content image(s) without alt text: " + ", ".join(alt_missing[:5]), "WARN")
    pics = re.findall(r"<picture\b[^>]*>(.*?)</picture>", text, re.S | re.I)
    bad_pics = [i + 1 for i, block in enumerate(pics) if "<img" not in block.lower()]
    ok(not bad_pics, "PICTURE_FALLBACK", "every <picture> has an <img> fallback", f"<picture> block(s) without <img> fallback: {bad_pics}", "WARN")
    big_imgs = []
    for im in content_images:
        src = im["src"]
        if RESOURCE_RE.match(src) or src.startswith("data:"):
            continue
        p = path.parent / src.split("?", 1)[0].lstrip("/")
        if p.is_file() and p.stat().st_size > 1_200_000:
            big_imgs.append(f"{src} ({p.stat().st_size / 1e6:.1f} MB)")
    ok(not big_imgs, "IMAGE_BUDGET", "no referenced image exceeds 1.2 MB", "large images (consider WebP/compression): " + ", ".join(big_imgs[:5]), "WARN")
    ok(2 <= len(badges) <= 8 or len(badges) == 0, "BADGES", f"{len(badges)} badge(s) — healthy range", f"{len(badges)} badges: keep only useful facts (2–8 recommended)", "WARN")
    badge_alt = [im["src"] for im in badges if not (im.get("alt") or "").strip()]
    ok(not badge_alt, "BADGE_ALT", "all badges have alt text", f"{len(badge_alt)} badge(s) missing alt text", "WARN")

    # Trust & maintenance
    license_linked = has_section["license"] or (path.parent / "LICENSE").exists() or bool(re.search(r"LICENSE", text))
    ok(license_linked, "LICENSE", "license is stated or linked", "no license section or LICENSE reference", "WARN")
    ok(has_section["contrib"] or (path.parent / "CONTRIBUTING.md").exists(), "CONTRIB", "contributing / citation guidance present", "no contributing or citation guidance (optional for small tools)", "WARN")
    tests_hint = bool(re.search(r"(test|pytest|vitest|jest|CI|workflow|benchmark|eval|复现|测试)", text, re.I))
    ok(tests_hint, "PROOF", "tests / CI / benchmark / evaluation mentioned", "no mention of tests, CI or evaluation evidence", "WARN")
    todo = sorted(set(TODO_RE.findall(text)))
    ok(not todo, "PLACEHOLDERS", "no TODO/TBD/FIXME/lorem ipsum placeholders", "placeholder text found: " + ", ".join(todo), "WARN")
    # type-specific hints
    type_missing = []
    if args.type in ("library", "cli"):
        if not re.search(r"(npm |pip |cargo |go install|brew |uv |pnpm |yarn |npx |pipx )", text):
            type_missing.append("a concrete package/install command")
    if args.type == "cli" and not re.search(r"```[^\n]*(bash|sh|shell|console|zsh)", text, re.I):
        type_missing.append("a shell example block")
    if args.type in ("dataset", "model") and not re.search(r"(license|licence|data|weights|download|huggingface|zenodo|doi)", text, re.I):
        type_missing.append("dataset/model access + license details")
    if args.type == "research" and not re.search(r"(paper|arxiv|citation|bibtex|cite|doi)", text, re.I):
        type_missing.append("paper / citation link")
    if type_missing:
        add("WARN", "TYPE_HINT", f"repo type '{args.type}' could use: " + "; ".join(type_missing))
    else:
        add("PASS", "TYPE_HINT", f"repo type '{args.type}' essentials present")
    if n_lines > 550:
        add("WARN", "LENGTH", f"{n_lines} lines — consider moving long reference material to docs/ or <details>")
    elif n_lines < 18:
        add("WARN", "LENGTH", f"only {n_lines} lines — likely too thin for a first-time reader")
    else:
        add("PASS", "LENGTH", f"{n_lines} lines — readable length")

    # raw markdown code fence balance
    fences = [l for l in lines if FENCE_RE.match(l)]
    ok(len(fences) % 2 == 0, "FENCES", "code fences are balanced", "unbalanced code fences (unclosed ``` or ~~~ block)", "FAIL")

    # ---------- score (100) ----------
    # Each bucket is a list of (points, condition). Core clarity/run/trust outrank pure decoration.
    pass_map = {f["code"]: f["level"] == "PASS" for f in findings}
    buckets = {
        "First screen & clarity (20)": [(5, pass_map.get("H1")), (5, pass_map.get("TAGLINE")), (5, pass_map.get("QUICKSTART_POS")), (3, pass_map.get("FIRST_VISUAL")), (2, pass_map.get("H1_LEN"))],
        "Quickstart & examples (20)": [(5, pass_map.get("INSTALL")), (4, pass_map.get("CODE_BLOCKS")), (3, pass_map.get("CODE_LANG")), (5, pass_map.get("USAGE")), (3, pass_map.get("DETAIL"))],
        "Structure & navigation (15)": [(4, pass_map.get("SECTIONS")), (4, pass_map.get("NAV")), (3, pass_map.get("HEADING_SKIP")), (2, pass_map.get("DUP_HEADINGS")), (2, pass_map.get("LOCAL_LINKS"))],
        "Visual craft & media (15)": [(4, pass_map.get("MEDIA")), (4, pass_map.get("ALT")), (2, pass_map.get("PICTURE_FALLBACK")), (2, pass_map.get("IMAGE_BUDGET")), (3, pass_map.get("BADGES"))],
        "Accessibility & hygiene (15)": [(5, pass_map.get("LOCAL_ASSETS")), (4, pass_map.get("BADGE_ALT")), (3, pass_map.get("FENCES")), (3, pass_map.get("TYPE_HINT"))],
        "Trust & maintenance (15)": [(4, pass_map.get("LICENSE")), (3, pass_map.get("CONTRIB")), (4, pass_map.get("PROOF")), (2, pass_map.get("PLACEHOLDERS")), (2, pass_map.get("LENGTH"))],
    }
    score = 0
    breakdown = {}
    for bname, items in buckets.items():
        got = sum(p for p, c in items if c)
        total = sum(p for p, _ in items)
        # scale bucket to its stated max (weights above sum to slightly different totals)
        stated = int(re.search(r"\((\d+)\)", bname).group(1))
        scaled = got / total * stated if total else 0
        score += scaled
        breakdown[bname] = {"got": round(scaled, 1), "max": stated, "raw": f"{got}/{total}"}
    score = round(score, 1)
    grade = "A+" if score >= 92 else "A" if score >= 85 else "B" if score >= 75 else "C" if score >= 60 else "D"
    fails = [f for f in findings if f["level"] == "FAIL"]
    warns = [f for f in findings if f["level"] == "WARN"]
    passes = [f for f in findings if f["level"] == "PASS"]

    report = {
        "readme": str(path), "type": args.type, "score": score, "grade": grade, "max": 100,
        "counts": {"pass": len(passes), "warn": len(warns), "fail": len(fails)},
        "breakdown": breakdown, "stats": inventory["stats"], "findings": findings,
    }
    if not args.quiet:
        print(f"README CHECK · {path}  ·  type={args.type}")
        print(f"SCORE: {score}/100  (grade {grade})  ·  {len(passes)} pass · {len(warns)} warn · {len(fails)} fail")
        for bname, v in breakdown.items():
            print(f"  {v['got']:5.1f}/{v['max']:<2d}  {bname}  [{v['raw']}]")
        print("Findings:")
        for f in fails + warns + passes:
            print(f"  {f['level']:4s} [{f['code']}] {f['msg']}")
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ok_exit = (not fails) and (score >= args.min_score)
    return 0 if ok_exit else 1


if __name__ == "__main__":
    raise SystemExit(main())

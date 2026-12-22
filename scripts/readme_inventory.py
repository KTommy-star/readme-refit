#!/usr/bin/env python3
"""readme_inventory.py — content-lock fingerprint and before/after diff for README refits.

Why: a README refit may change layout, wrappers, badges, illustrations and whitespace,
but must NOT silently drop, rewrite or alter the existing copy, links, code, numbers
or images. This tool fingerprints the visible content units of a README and verifies
that every baseline unit still exists in the refitted file.

Usage:
    python3 scripts/readme_inventory.py README.md --json baseline.json
    python3 scripts/readme_inventory.py README.new.md --compare baseline.json
    python3 scripts/readme_inventory.py README.new.md --compare baseline.json --fail-on-additions
    python3 scripts/readme_inventory.py README.new.md --compare baseline.json --report change-report.md

Exit codes:
    0  no baseline content was lost (additions may exist; listed in the report)
    1  baseline content was lost or altered
    2  usage / IO error

Stdlib only. Markdown/HTML is parsed by a deliberately conservative line parser:
fenced code, headings, list items, tables, blockquotes, raw HTML lines and paragraphs.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path

SCHEMA = "readme-inventory/1.0"
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})\s*([^`\s]*)\s*$")
HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
LIST_RE = re.compile(r"^(\s*)(?:[-*+]|\d+[.)])\s+(.*)$")
TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$")
HR_RE = re.compile(r"^\s{0,3}([-*_]\s*){3,}$")
HTML_START_RE = re.compile(r"^\s{0,3}<[A-Za-z!/]")
COMMENT_START_RE = re.compile(r"^\s*<!--")

MD_IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\)")
MD_LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\)")
REF_LINK_RE = re.compile(r"^\s{0,3}\[([^\]]+)\]:\s*<?([^\s>]+)>?")
HTML_IMG_RE = re.compile(r"<img\b[^>]*>", re.I)
HTML_ATTR_RE = re.compile(r"""([a-zA-Z_:][-a-zA-Z0-9_:.]*)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""")
HTML_A_RE = re.compile(r"<a\b[^>]*>", re.I)
HTML_SOURCE_RE = re.compile(r"<source\b[^>]*>", re.I)
INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
NUMBER_RE = re.compile(r"(?<![A-Za-z_])\d+(?:[.,/]\d+)*%?")
TAG_RE = re.compile(r"<[^>]+>")


def clean_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def strip_tags(s: str) -> str:
    s = TAG_RE.sub(lambda m: " " if re.match(r"</?(?:p|div|br|li|tr|td|th|h[1-6]|details|summary|blockquote|picture)\b", m.group(0), re.I) else "", s)
    return html.unescape(s)


def normalize_inline(raw: str) -> str:
    """Markdown/HTML inline -> visible text, ignoring presentation-only syntax."""
    s = raw
    s = re.sub(r"<!--.*?-->", " ", s, flags=re.S)
    # images: alt is not visible text (tracked separately); sources/picture add nothing
    s = MD_IMAGE_RE.sub("", s)
    s = re.sub(r"<img\b[^>]*>", "", s, flags=re.I)
    s = re.sub(r"<source\b[^>]*>", "", s, flags=re.I)
    # links -> visible label
    s = MD_LINK_RE.sub(lambda m: m.group(1), s)
    # reference definitions have no visible body; drop pure ref-def lines
    s = re.sub(r"^\s{0,3}\[[^\]]+\]:\s*\S+.*$", "", s, flags=re.M)
    # autolinks / raw URLs stay as visible text
    s = strip_tags(s)
    # emphasis markers are presentation; keep their content
    s = re.sub(r"(\*\*|__)(.+?)\1", r"\2", s)
    s = re.sub(r"~~(.+?)~~", r"\1", s)
    s = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"\1", s)
    s = re.sub(r"(?<![\w_])_([^_\n]+)_(?![\w_])", r"\1", s)
    # inline code keeps its content (it is content), drop backticks
    s = INLINE_CODE_RE.sub(r"\1", s)
    s = s.replace("\\|", "|")
    return clean_ws(s)


def attrs(tag: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for m in HTML_ATTR_RE.finditer(tag):
        out[m.group(1).lower()] = html.unescape(m.group(2) if m.group(2) is not None else (m.group(3) if m.group(3) is not None else m.group(4) or ""))
    return out


def table_row_cells(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def is_block_start(lines: list[str], i: int) -> bool:
    line = lines[i]
    if not line.strip():
        return True
    return bool(
        FENCE_RE.match(line)
        or HEADING_RE.match(line)
        or LIST_RE.match(line)
        or COMMENT_START_RE.match(line)
        or line.lstrip().startswith(">")
        or HR_RE.match(line)
        or HTML_START_RE.match(line)
        or (line.lstrip().startswith("|") and i + 1 < len(lines) and TABLE_SEP_RE.match(lines[i + 1]))
    )


class Collector:
    def __init__(self) -> None:
        self.blocks: list[dict] = []
        self.code_blocks: list[str] = []
        self.links: list[dict] = []
        self.images: list[dict] = []
        self.inline_code: list[str] = []
        self.numbers: list[str] = []

    def add_block(self, kind: str, text: str, raw: str = "") -> None:
        text = clean_ws(text)
        if text:
            self.blocks.append({"kind": kind, "text": text})
        if raw:
            self.scan_inline(raw)

    def add_code(self, code: str, lang: str) -> None:
        code = code.rstrip("\n")
        if code.strip():
            self.code_blocks.append(code)
            self.blocks.append({"kind": "code", "text": clean_ws(code), "lang": lang})

    def scan_inline(self, raw: str) -> None:
        for m in MD_IMAGE_RE.finditer(raw):
            self.images.append({"src": m.group(2), "alt": m.group(1).strip(), "via": "markdown"})
        for m in HTML_IMG_RE.finditer(raw):
            a = attrs(m.group(0))
            if "src" in a:
                self.images.append({"src": a["src"], "alt": a.get("alt", "").strip(), "via": "html"})
        for m in HTML_SOURCE_RE.finditer(raw):
            a = attrs(m.group(0))
            if "srcset" in a:
                # srcset may contain comma-separated candidates; keep each URL
                for cand in a["srcset"].split(","):
                    url = cand.strip().split(" ")[0]
                    if url:
                        self.images.append({"src": url, "alt": "", "via": "source"})
        for m in MD_LINK_RE.finditer(raw):
            self.links.append({"url": m.group(2), "text": clean_ws(m.group(1)), "via": "markdown"})
        for m in HTML_A_RE.finditer(raw):
            a = attrs(m.group(0))
            if "href" in a:
                self.links.append({"url": a["href"], "text": "", "via": "html"})
        for line in raw.splitlines():
            m = REF_LINK_RE.match(line)
            if m:
                self.links.append({"url": m.group(2), "text": "", "via": "ref"})
        for m in INLINE_CODE_RE.finditer(raw):
            tok = m.group(1).strip()
            if tok:
                self.inline_code.append(tok)
        for m in NUMBER_RE.finditer(normalize_inline(raw)):
            self.numbers.append(m.group(0))


def extract(text: str) -> dict:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    c = Collector()
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        # HTML comment block
        if line.lstrip().startswith("<!--"):
            j = i
            buf = []
            while j < n:
                buf.append(lines[j])
                if "-->" in lines[j]:
                    break
                j += 1
            i = j + 1
            continue
        # fenced code
        m = FENCE_RE.match(line)
        if m:
            fence = m.group(1)
            lang = (m.group(2) or "").strip()
            j = i + 1
            buf = []
            while j < n and not re.match(r"^\s{0,3}" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}\s*$", lines[j]):
                buf.append(lines[j])
                j += 1
            c.add_code("\n".join(buf), lang)
            i = j + 1
            continue
        # table
        if line.lstrip().startswith("|") and i + 1 < n and TABLE_SEP_RE.match(lines[i + 1]):
            j = i
            rows = []
            while j < n and lines[j].strip() and lines[j].lstrip().startswith("|"):
                if j != i + 1:
                    rows.append(" | ".join(clean_ws(normalize_inline(cell)) for cell in table_row_cells(lines[j])))
                j += 1
            raw = "\n".join(lines[i:j])
            c.add_block("table", " ".join(rows), raw)
            i = j
            continue
        # horizontal rule (presentation only)
        if HR_RE.match(line):
            i += 1
            continue
        # heading
        m = HEADING_RE.match(line)
        if m and not line.lstrip().startswith("#!"):
            c.add_block("heading", normalize_inline(m.group(2)), m.group(2))
            i += 1
            continue
        # list item (+ indented / lazy continuation)
        m = LIST_RE.match(line)
        if m:
            j = i + 1
            buf = [m.group(2)]
            while j < n and lines[j].strip():
                nxt = lines[j]
                if LIST_RE.match(nxt) or HEADING_RE.match(nxt) or FENCE_RE.match(nxt) or HR_RE.match(nxt) or COMMENT_START_RE.match(nxt) or nxt.lstrip().startswith(">") or HTML_START_RE.match(nxt):
                    break
                if nxt.lstrip().startswith("|") and j + 1 < n and TABLE_SEP_RE.match(lines[j + 1]):
                    break
                buf.append(nxt.strip())
                j += 1
            raw = "\n".join(lines[i:j])
            body = " ".join(buf)
            body = re.sub(r"^\[[ xX]\]\s+", "", body)  # task checkbox is presentation
            c.add_block("list", normalize_inline(body), raw)
            i = j
            continue
        # blockquote
        if line.lstrip().startswith(">"):
            j = i
            buf = []
            raw_lines = []
            while j < n and lines[j].strip() and lines[j].lstrip().startswith(">"):
                raw_lines.append(lines[j])
                buf.append(re.sub(r"^\s*>\s?", "", lines[j]))
                j += 1
            raw = "\n".join(raw_lines)
            c.add_block("quote", normalize_inline(" ".join(buf)), raw)
            i = j
            continue
        # raw HTML block (contiguous lines starting with '<')
        if HTML_START_RE.match(line):
            j = i
            buf = []
            while j < n and lines[j].strip() and (HTML_START_RE.match(lines[j]) or not is_block_start(lines, j)):
                buf.append(lines[j])
                j += 1
            raw = "\n".join(buf)
            c.add_block("html", normalize_inline(raw), raw)
            i = j
            continue
        # paragraph
        j = i + 1
        buf = [line.strip()]
        while j < n and lines[j].strip() and not is_block_start(lines, j):
            buf.append(lines[j].strip())
            j += 1
        raw = "\n".join(lines[i:j])
        c.add_block("paragraph", normalize_inline(" ".join(buf)), raw)
        i = j

    def counted(items: list[str]) -> list[dict]:
        cnt = Counter(items)
        return [{"value": k, "count": v} for k, v in sorted(cnt.items())]

    link_cnt = Counter((x["url"], x["text"]) for x in c.links)
    links = [{"url": u, "text": t, "count": n} for (u, t), n in sorted(link_cnt.items())]
    img_cnt = Counter((x["src"], x["alt"], x["via"]) for x in c.images)
    images = [{"src": s, "alt": a, "via": v, "count": n} for (s, a, v), n in sorted(img_cnt.items())]

    canon = {
        "blocks": sorted(Counter(f"{b['kind']}:{b['text']}" for b in c.blocks).items()),
        "code": sorted(Counter(c.code_blocks).items()),
        "links": sorted(link_cnt.items()),
        "images": sorted(img_cnt.items()),
        "inline_code": sorted(Counter(c.inline_code).items()),
        "numbers": sorted(Counter(c.numbers).items()),
    }
    digest = hashlib.sha256(json.dumps(canon, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    return {
        "schema": SCHEMA,
        "sha256_raw": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "content_sha256": digest,
        "stats": {
            "lines": len(lines),
            "blocks": len(c.blocks),
            "headings": sum(1 for b in c.blocks if b["kind"] == "heading"),
            "code_blocks": len(c.code_blocks),
            "links": len(c.links),
            "images": len(c.images),
            "inline_code": len(c.inline_code),
            "numbers": len(c.numbers),
        },
        "blocks": c.blocks,
        "links": links,
        "images": images,
        "inline_code": counted(c.inline_code),
        "numbers": counted(c.numbers),
    }


def wordish_tokens(text: str) -> Counter:
    # Latin/number words + CJK characters, lowercased, so reflow can be told from loss
    latin = re.findall(r"[A-Za-z0-9_./:+-]+", text.lower())
    cjk = re.findall(r"[\u3400-\u9fff]", text)
    return Counter(latin + cjk)


def fmt_sample(items: list[str], limit: int = 8) -> str:
    if not items:
        return "—"
    shown = [s if len(s) <= 100 else s[:97] + "..." for s in items[:limit]]
    extra = f" (+{len(items) - limit} more)" if len(items) > limit else ""
    return "; ".join(shown) + extra


def compare(base: dict, cand: dict) -> dict:
    b_blocks = Counter((b["kind"], b["text"]) for b in base.get("blocks", []))
    c_blocks = Counter((b["kind"], b["text"]) for b in cand.get("blocks", []))
    b_texts = Counter(b["text"] for b in base.get("blocks", []))
    c_texts = Counter(b["text"] for b in cand.get("blocks", []))
    # Reflow tolerance without weakening the copy lock: a baseline block may change its
    # Markdown container (e.g. paragraph <-> list) or be split/merged ONLY if the exact
    # normalized text still appears contiguously inside the candidate's text stream.
    cand_body = "\n".join(b["text"] for b in cand.get("blocks", []))
    cand_body_count = Counter()
    missing_blocks, reflowed = [], []
    for (kind, text), count in sorted(b_blocks.items()):
        have = c_blocks.get((kind, text), 0)
        if have >= count:
            continue
        need_any = count - have
        have_any = c_texts.get(text, 0)
        if have_any >= count:
            reflowed.append(text)
            continue
        # allow container change / split when the exact string survives contiguously
        if cand_body.count(text) >= count:
            reflowed.append(text)
        else:
            missing_blocks.append(text)

    # code blocks exact (raw code text; whitespace inside code matters)
    missing_code = []
    b_code_raw = Counter(base.get("_code_raw", []))
    c_code_raw = Counter(cand.get("_code_raw", []))
    for code, cnt in sorted(b_code_raw.items()):
        if c_code_raw.get(code, 0) < cnt:
            missing_code.append(code)

    # links (by URL only; link label edits count as text edits handled in blocks)
    b_links = Counter()
    c_links = Counter()
    for l in base.get("links", []):
        b_links[l["url"]] += l["count"]
    for l in cand.get("links", []):
        c_links[l["url"]] += l["count"]
    missing_links = sorted(u for u, n in b_links.items() if c_links.get(u, 0) < n)
    added_links = sorted(u for u, n in c_links.items() if b_links.get(u, 0) < n)

    # images by src; alt changes reported separately
    b_imgs = Counter()
    c_imgs = Counter()
    for im in base.get("images", []):
        b_imgs[im["src"]] += im["count"]
    for im in cand.get("images", []):
        c_imgs[im["src"]] += im["count"]
    missing_images = sorted(s for s, n in b_imgs.items() if c_imgs.get(s, 0) < n)
    added_images = sorted(s for s, n in c_imgs.items() if b_imgs.get(s, 0) < n)
    # alt regression: existing non-empty alt changed or emptied for a kept src
    alt_changed = []
    c_alt_by_src: dict[str, set[str]] = {}
    for im in cand.get("images", []):
        c_alt_by_src.setdefault(im["src"], set()).add(im["alt"])
    for im in base.get("images", []):
        if im["alt"] and im["src"] in c_alt_by_src and im["alt"] not in c_alt_by_src[im["src"]]:
            alt_changed.append(f"{im['src']} (was: {im['alt']!r})")

    b_inline = Counter({x["value"]: x["count"] for x in base.get("inline_code", [])})
    c_inline = Counter({x["value"]: x["count"] for x in cand.get("inline_code", [])})
    missing_inline = sorted(v for v, n in b_inline.items() if c_inline.get(v, 0) < n)
    added_inline = sorted(v for v, n in c_inline.items() if b_inline.get(v, 0) < n)

    b_nums = Counter({x["value"]: x["count"] for x in base.get("numbers", [])})
    c_nums = Counter({x["value"]: x["count"] for x in cand.get("numbers", [])})
    missing_numbers = sorted(v for v, n in b_nums.items() if c_nums.get(v, 0) < n)
    added_numbers = sorted(v for v, n in c_nums.items() if b_nums.get(v, 0) < n)

    # additions at block level
    added_blocks = []
    for (kind, text), cnt in sorted(c_blocks.items()):
        if cnt > b_blocks.get((kind, text), 0):
            added_blocks.append(f"[{kind}] {text}")

    failed = bool(missing_blocks or missing_code or missing_links or missing_images or missing_inline or missing_numbers)
    additions = bool(added_blocks or added_links or added_images or added_inline or added_numbers)
    return {
        "failed": failed,
        "has_additions": additions,
        "missing_blocks": missing_blocks,
        "reflowed_blocks": reflowed,
        "missing_code": missing_code,
        "missing_links": missing_links,
        "missing_images": missing_images,
        "alt_changed": sorted(set(alt_changed)),
        "missing_inline_code": missing_inline,
        "missing_numbers": missing_numbers,
        "added_blocks": added_blocks,
        "added_links": added_links,
        "added_images": added_images,
        "added_inline_code": added_inline,
        "added_numbers": added_numbers,
        "summary": {
            "baseline_blocks": sum(b_blocks.values()),
            "candidate_blocks": sum(c_blocks.values()),
            "missing_blocks": len(missing_blocks),
            "reflowed_blocks": len(reflowed),
            "missing_links": len(missing_links),
            "missing_images": len(missing_images),
            "missing_code": len(missing_code),
            "missing_inline_code": len(missing_inline),
            "missing_numbers": len(missing_numbers),
            "added_blocks": len(added_blocks),
            "added_links": len(added_links),
            "added_images": len(added_images),
        },
    }


def print_compare(res: dict, source: str) -> None:
    if res["failed"]:
        print("CONTENT LOCK: FAIL — baseline content is missing or altered")
    else:
        print("CONTENT LOCK: PASS — every baseline block, code block, link, image, inline code token and number is still present")
    print(f"  source: {source}")
    s = res["summary"]
    print(f"  blocks: baseline {s['baseline_blocks']} -> candidate {s['candidate_blocks']}  (missing {s['missing_blocks']}, reflowed {s['reflowed_blocks']}, added {s['added_blocks']})")
    if res["missing_blocks"]:
        print("  MISSING / ALTERED blocks: " + fmt_sample(res["missing_blocks"]))
    if res["missing_code"]:
        print("  MISSING code blocks: " + fmt_sample(res["missing_code"], 3))
    if res["missing_links"]:
        print("  MISSING links: " + fmt_sample(res["missing_links"], 12))
    if res["missing_images"]:
        print("  MISSING images: " + fmt_sample(res["missing_images"], 12))
    if res["missing_inline_code"]:
        print("  MISSING inline code: " + fmt_sample(res["missing_inline_code"], 12))
    if res["missing_numbers"]:
        print("  MISSING numbers: " + fmt_sample(res["missing_numbers"], 20))
    if res["alt_changed"]:
        print("  CHANGED alt text (warn): " + fmt_sample(res["alt_changed"], 8))
    if res["reflowed_blocks"]:
        print("  Reflowed (same words, different wrapping/structure; OK): " + fmt_sample(res["reflowed_blocks"], 3))
    if res["has_additions"]:
        print("  Additions (review allowed in REFIT; forbidden with --fail-on-additions):")
        if res["added_blocks"]:
            print("    text blocks: " + fmt_sample(res["added_blocks"], 6))
        if res["added_links"]:
            print("    links: " + fmt_sample(res["added_links"], 8))
        if res["added_images"]:
            print("    images: " + fmt_sample(res["added_images"], 8))
        if res["added_inline_code"]:
            print("    inline code: " + fmt_sample(res["added_inline_code"], 8))
        if res["added_numbers"]:
            print("    numbers: " + fmt_sample(res["added_numbers"], 10))
    else:
        print("  Additions: none (pure presentation refit)")


def report_md(res: dict, base_name: str, cand_name: str) -> str:
    lines = [
        "# Content-lock report",
        "",
        f"- Baseline: `{base_name}`",
        f"- Candidate: `{cand_name}`",
        f"- Verdict: **{'FAIL' if res['failed'] else 'PASS'}** — baseline blocks, code, links, images, inline code and numbers {'lost' if res['failed'] else 'preserved'}",
        "",
        "## Summary",
        "",
        "| Check | Missing / changed | Added |",
        "| --- | ---: | ---: |",
        f"| Text blocks | {res['summary']['missing_blocks']} | {res['summary']['added_blocks']} |",
        f"| Code blocks | {res['summary']['missing_code']} | — |",
        f"| Links | {res['summary']['missing_links']} | {res['summary']['added_links']} |",
        f"| Images | {res['summary']['missing_images']} | {res['summary']['added_images']} |",
        f"| Inline code tokens | {res['summary']['missing_inline_code']} | — |",
        f"| Numbers | {res['summary']['missing_numbers']} | — |",
        f"| Reflowed blocks (same words) | {res['summary']['reflowed_blocks']} | — |",
        "",
    ]
    for title, key in [
        ("Missing / altered blocks", "missing_blocks"),
        ("Missing code blocks", "missing_code"),
        ("Missing links", "missing_links"),
        ("Missing images", "missing_images"),
        ("Changed alt text (warn)", "alt_changed"),
        ("Missing inline code", "missing_inline_code"),
        ("Missing numbers", "missing_numbers"),
        ("Added text blocks (review)", "added_blocks"),
        ("Added links", "added_links"),
        ("Added images", "added_images"),
        ("Added inline code", "added_inline_code"),
        ("Added numbers", "added_numbers"),
    ]:
        if res.get(key):
            lines += [f"## {title}", ""] + [f"- `{x}`" if "`" not in x else f"- {x}" for x in res[key]] + [""]
    return "\n".join(lines).rstrip() + "\n"


def load_readme(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    inv = extract(text)
    # raw code blocks for exact comparison (extract() stores normalized text in blocks)
    raw_codes: list[str] = []
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    i = 0
    while i < len(lines):
        m = FENCE_RE.match(lines[i])
        if m:
            fence = m.group(1)
            j = i + 1
            buf = []
            while j < len(lines) and not re.match(r"^\s{0,3}" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}\s*$", lines[j]):
                buf.append(lines[j])
                j += 1
            code = "\n".join(buf).rstrip("\n")
            if code.strip():
                raw_codes.append(code)
            i = j + 1
        else:
            i += 1
    inv["_code_raw"] = raw_codes
    return inv


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("readme", help="README file to fingerprint or check")
    ap.add_argument("--json", dest="json_out", help="write baseline inventory JSON to this path")
    ap.add_argument("--compare", metavar="BASELINE.json", help="compare README against a saved baseline inventory")
    ap.add_argument("--fail-on-additions", action="store_true", help="also fail when new text/links/images/numbers are added (strict presentation-only refit)")
    ap.add_argument("--report", metavar="REPORT.md", help="write a Markdown change report")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)
    path = Path(args.readme)
    if not path.exists():
        print(f"error: no such file: {path}", file=sys.stderr)
        return 2
    inv = load_readme(path)
    if args.compare:
        bpath = Path(args.compare)
        if not bpath.exists():
            print(f"error: no such baseline: {bpath}", file=sys.stderr)
            return 2
        base = json.loads(bpath.read_text(encoding="utf-8"))
        res = compare(base, inv)
        if not args.quiet:
            print_compare(res, str(path))
        failed = res["failed"] or (args.fail_on_additions and res["has_additions"])
        if args.fail_on_additions and res["has_additions"] and not res["failed"]:
            print("CONTENT LOCK: FAIL — additions found under --fail-on-additions (pure presentation-only refit required)")
        if args.report:
            Path(args.report).write_text(report_md(res, bpath.name, path.name), encoding="utf-8")
        return 1 if failed else 0
    payload = {k: v for k, v in inv.items() if not k.startswith("_")}
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not args.quiet:
        st = inv["stats"]
        print(f"README INVENTORY · {path}")
        print(f"  content sha256: {inv['content_sha256']}")
        print(f"  blocks: {st['blocks']} (headings {st['headings']}, code {st['code_blocks']}) · links {st['links']} · images {st['images']} · inline code {st['inline_code']} · numbers {st['numbers']}")
        if args.json_out:
            print(f"  baseline written: {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""repo_scan.py — read-only repository reconnaissance for README authoring / refitting.

Scans a local repo and prints a Markdown brief (or JSON): detected identity, likely
install/test commands, existing docs, CI, license, tests, images and README anatomy.
It never invents facts: anything not found is listed under "Needs confirmation".

Usage:
    python3 scripts/repo_scan.py . 
    python3 scripts/repo_scan.py /path/to/repo --out docs/repo-brief.md
    python3 scripts/repo_scan.py . --json docs/repo-brief.json
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from readme_inventory import load_readme  # noqa: E402

SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "dist", "build", ".next", ".nuxt", ".venv", "venv", "env",
             "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", "vendor", "target", "coverage", ".idea", ".vscode"}
EXT_LANG = {".py": "Python", ".js": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript", ".ts": "TypeScript",
            ".tsx": "TypeScript", ".jsx": "JavaScript", ".go": "Go", ".rs": "Rust", ".java": "Java", ".kt": "Kotlin",
            ".swift": "Swift", ".c": "C", ".h": "C/C++ header", ".cc": "C++", ".cpp": "C++", ".hpp": "C++ header",
            ".cs": "C#", ".rb": "Ruby", ".php": "PHP", ".sh": "Shell", ".bash": "Shell", ".zsh": "Shell",
            ".sql": "SQL", ".r": "R", ".R": "R", ".jl": "Julia", ".lua": "Lua", ".dart": "Dart", ".scala": "Scala",
            ".html": "HTML", ".css": "CSS", ".scss": "SCSS", ".vue": "Vue", ".svelte": "Svelte", ".ipynb": "Jupyter",
            ".tex": "TeX", ".md": "Markdown", ".yaml": "YAML", ".yml": "YAML", ".toml": "TOML", ".json": "JSON"}


def read_text(path: Path, limit: int = 400_000) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")[:limit]
    except OSError:
        return ""


def find_first(root: Path, names: list[str], depth: int = 2) -> Path | None:
    for name in names:
        p = root / name
        if p.exists():
            return p
    # shallow search
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        rel_depth = len(Path(dirpath).relative_to(root).parts)
        if rel_depth >= depth:
            dirnames[:] = []
        for name in names:
            if name in filenames:
                return Path(dirpath) / name
    return None


def first_h1(text: str) -> str:
    """First level-1 Markdown heading outside fenced code blocks."""
    in_fence = None
    for line in text.replace("\r\n", "\n").splitlines():
        m = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if m:
            f = m.group(1)
            if in_fence is None:
                in_fence = f
            elif f[0] == in_fence[0] and len(f) >= len(in_fence):
                in_fence = None
            continue
        if in_fence is None:
            h = re.match(r"^\s{0,3}#\s+(.+?)\s*#*\s*$", line)
            if h:
                return h.group(1).strip()
    return ""


def parse_package_json(p: Path) -> dict:
    try:
        d = json.loads(read_text(p) or "{}")
    except Exception:
        return {}
    out = {k: d.get(k) for k in ("name", "description", "version", "license", "packageManager") if d.get(k)}
    if isinstance(d.get("repository"), dict):
        out["repository"] = d["repository"].get("url")
    elif isinstance(d.get("repository"), str):
        out["repository"] = d["repository"]
    if isinstance(d.get("scripts"), dict):
        out["scripts"] = d["scripts"]
    if d.get("bin"):
        out["bin"] = d["bin"] if isinstance(d["bin"], str) else list(d["bin"].keys())
    if d.get("main"):
        out["main"] = d["main"]
    deps = list((d.get("dependencies") or {}).keys())
    dev = list((d.get("devDependencies") or {}).keys())
    if deps:
        out["dependencies"] = deps[:14]
    if dev:
        out["devDependencies"] = dev[:14]
    return out


def parse_pyproject(p: Path) -> dict:
    s = read_text(p)
    out = {}
    for key in ("name", "version", "description", "requires-python"):
        m = re.search(rf'(?m)^\s*{re.escape(key)}\s*=\s*["\']([^"\']+)["\']', s)
        if m:
            out[key.replace("requires-python", "requiresPython")] = m.group(1)
    m = re.search(r"(?ms)^\s*\[project\.scripts\](.*?)(?=^\s*\[|\Z)", s)
    if m:
        out["scripts"] = re.findall(r"^\s*([A-Za-z0-9_.-]+)\s*=", m.group(1), flags=re.M)
    m = re.search(r"(?ms)^\s*dependencies\s*=\s*\[(.*?)\]", s)
    if m:
        out["dependencies"] = re.findall(r'["\']([^"\']+)["\']', m.group(1))[:12]
    m = re.search(r"(?ms)^\s*\[tool\.(pytest|ruff|black|mypy)|^\[tool\.poetry\]", s)
    if m:
        out.setdefault("tooling", []).append("pyproject tool sections")
    return {k: v for k, v in out.items() if v}


def parse_cargo(p: Path) -> dict:
    s = read_text(p)
    out = {}
    for key in ("name", "version", "description", "license", "edition"):
        m = re.search(rf'(?m)^\s*{key}\s*=\s*["\']([^"\']+)["\']', s[:4000])
        if m:
            out[key] = m.group(1)
    if re.search(r"(?m)^\s*\[\[bin\]\]", s):
        out["bin"] = True
    return out


def parse_gomod(p: Path) -> dict:
    s = read_text(p)
    out = {}
    m = re.search(r"(?m)^module\s+(\S+)", s)
    if m:
        out["module"] = m.group(1)
    m = re.search(r"(?m)^go\s+(\S+)", s)
    if m:
        out["go"] = m.group(1)
    return out


def parse_makefile(p: Path) -> list[str]:
    s = read_text(p)
    return re.findall(r"(?m)^([A-Za-z0-9_.-]+)\s*:(?!=)", s)[:25]


def find_shebang_cli(root: Path) -> list[str]:
    out = []
    for p in root.rglob("*"):
        if len(out) >= 6:
            break
        if not p.is_file() or any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.suffix in (".py", "") and p.stat().st_size < 80_000:
            head = read_text(p, 400)
            if head.startswith("#!") and ("python" in head.splitlines()[0] or "node" in head.splitlines()[0]):
                out.append(str(p.relative_to(root)))
    return out


def scan(root: Path) -> dict:
    root = root.resolve()
    file_count = 0
    lang_bytes: Counter = Counter()
    lang_files: Counter = Counter()
    top_dirs = []
    try:
        top_dirs = sorted(p.name for p in root.iterdir() if p.is_dir() and p.name not in SKIP_DIRS and not p.name.startswith("."))[:20]
    except OSError:
        pass
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for fn in filenames:
            p = Path(dirpath) / fn
            try:
                sz = p.stat().st_size
            except OSError:
                continue
            file_count += 1
            lang = EXT_LANG.get(p.suffix)
            if lang == "Markdown" and ("README" in p.name.upper() or p.name.lower().startswith("readme")):
                lang = "Markdown (README)"
            if lang and sz < 1_500_000:
                lang_bytes[lang] += sz
                lang_files[lang] += 1

    docs = {name: (root / name).exists() for name in
            ["README.md", "README.rst", "README.txt", "LICENSE", "LICENSE.md", "CONTRIBUTING.md", "CITATION.cff",
             "CHANGELOG.md", "CODE_OF_CONDUCT.md", "SECURITY.md", "Makefile", "Dockerfile", "docker-compose.yml",
             ".github/ISSUE_TEMPLATE", ".github/workflows"]}
    docs["docs_dir"] = (root / "docs").is_dir()
    docs["tests_dir"] = any((root / d).is_dir() for d in ("tests", "test", "__tests__", "spec"))

    manifests = {}
    pj = root / "package.json"
    if pj.exists():
        manifests["package.json"] = parse_package_json(pj)
    pp = root / "pyproject.toml"
    if pp.exists():
        manifests["pyproject.toml"] = parse_pyproject(pp)
    cargo = root / "Cargo.toml"
    if cargo.exists():
        manifests["Cargo.toml"] = parse_cargo(cargo)
    gomod = root / "go.mod"
    if gomod.exists():
        manifests["go.mod"] = parse_gomod(gomod)
    if (root / "setup.py").exists():
        s = read_text(root / "setup.py")
        m = re.search(r"name\s*=\s*[\"']([^\"']+)", s)
        manifests["setup.py"] = {"name": m.group(1)} if m else {}
    if (root / "requirements.txt").exists():
        deps = [l.strip() for l in read_text(root / "requirements.txt").splitlines() if l.strip() and not l.strip().startswith("#")]
        manifests["requirements.txt"] = {"packages": deps[:14], "count": len(deps)}
    mf = find_first(root, ["Makefile"])
    make_targets = parse_makefile(mf) if mf else []

    readme_info = None
    readme_path = next((root / n for n in ("README.md", "README.MD", "readme.md") if (root / n).exists()), None)
    if readme_path:
        inv = load_readme(readme_path)
        h1 = first_h1(read_text(readme_path))
        heads = [b["text"] for b in inv["blocks"] if b["kind"] == "heading"][:20]
        readme_info = {"path": str(readme_path.relative_to(root)), "sha256": inv["sha256_raw"], "content_sha256": inv["content_sha256"],
                       "h1": h1, "headings": heads, "stats": inv["stats"]}

    image_files = [str(p.relative_to(root)) for p in root.rglob("*")
                   if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg")
                   and not any(part in SKIP_DIRS for part in p.parts)][:30]

    out = {
        "root": str(root), "name": root.name, "file_count": file_count,
        "top_dirs": top_dirs,
        "languages": [{"language": k, "files": lang_files[k], "bytes": v} for k, v in lang_bytes.most_common(10)],
        "docs": docs, "manifests": manifests, "make_targets": make_targets,
        "readme": readme_info, "image_files": image_files,
    }
    return out


def to_markdown(d: dict) -> str:
    L = [f"# Repo brief — `{d['name']}`", "", f"> Read-only scan of `{d['root']}` · {d['file_count']} files. Confirm every item before writing; do not invent facts.", ""]
    langs = ", ".join(f"{x['language']} ({x['files']} files)" for x in d["languages"]) or "not detected"
    L += ["## 1. Snapshot", "", f"- Top-level directories: {', '.join('`' + x + '`' for x in d['top_dirs']) or '—'}",
          f"- Languages by bytes: {langs}", f"- README: {('`' + d['readme']['path'] + '` (' + str(d['readme']['stats']['lines']) + ' lines, ' + str(d['readme']['stats']['headings']) + ' headings)') if d['readme'] else 'none found'}"]
    if d["readme"]:
        L.append(f"- Current H1: {d['readme']['h1'] or '—'}")
        L.append(f"- Existing headings: {' · '.join(d['readme']['headings'][:14]) or '—'}")
    found = [k for k, v in d["docs"].items() if v]
    missing = [k for k, v in d["docs"].items() if not v and k not in ("README.rst", "README.txt", "README.md")]
    L += [f"- Docs present: {', '.join('`' + x + '`' for x in found) or '—'}", f"- Not found: {', '.join('`' + x + '`' for x in missing) or '—'}", ""]
    L += ["## 2. Identity & manifests", ""]
    if not d["manifests"]:
        L.append("- No standard manifest detected. Ask the maintainer for name, one-liner, install command and supported platforms.")
    for name, info in d["manifests"].items():
        L.append(f"### `{name}`")
        for k in ("name", "description", "version", "license", "requiresPython", "go", "module", "edition", "repository"):
            if info.get(k):
                L.append(f"- {k}: `{info[k]}`")
        if info.get("scripts"):
            L.append("- scripts/bin: " + ", ".join(f"`{s}`" for s in (info["scripts"] if isinstance(info["scripts"], list) else list(info["scripts"].keys()))[:16]))
        if info.get("dependencies"):
            L.append("- dependencies: " + ", ".join(f"`{x}`" for x in info["dependencies"][:12]))
        if info.get("packages"):
            L.append(f"- requirements ({info.get('count', len(info['packages']))}): " + ", ".join(f"`{x}`" for x in info["packages"][:12]))
        L.append("")
    if d["make_targets"]:
        L += ["### Make targets", "", ", ".join(f"`{t}`" for t in d["make_targets"]), ""]

    L += ["## 3. README authoring checklist (grounded in the scan)", ""]
    checks = [
        ("What it is + who it is for", "Confirm one-sentence description from maintainer or manifest; state audience."),
        ("Install / quickstart", "Use only commands from real manifests, Makefile, or maintainer; run them or mark as unverified."),
        ("Usage example", "Take from examples/, tests/, CLI --help or docs; never invent output."),
        ("Screenshots / demo", f"{len(d['image_files'])} image asset(s) found in repo" + (": " + ", ".join("`" + x + "`" for x in d["image_files"][:8]) if d["image_files"] else " — ask for a screenshot or build an editorial illustration instead.")),
        ("Proof (tests / benchmark / CI)", "Tests dir: " + ("yes" if d["docs"]["tests_dir"] else "not found") + "; CI workflows: " + ("yes" if d["docs"][".github/workflows"] else "not found") + ". Link real runs or state what is not available."),
        ("License / citation", "LICENSE: " + ("yes" if (d["docs"]["LICENSE"] or d["docs"]["LICENSE.md"]) else "not found") + "; CITATION.cff: " + ("yes" if d["docs"]["CITATION.cff"] else "not found") + "."),
        ("Contributing", "CONTRIBUTING: " + ("yes" if d["docs"]["CONTRIBUTING.md"] else "not found") + ". Add only if maintainer wants contributions."),
    ]
    for title, note in checks:
        L.append(f"- [ ] **{title}** — {note}")
    L += ["", "## 4. Needs confirmation", "", "- Supported OS / runtimes:", "- Audience / positioning (library, CLI, app, dataset, model, research tool):", "- Screenshots or demo links (if none in repo):", "- Maintainer-approved claims, benchmarks and badges:", ""]
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", nargs="?", default=".", help="repository directory (default: .)")
    ap.add_argument("--out", help="write Markdown brief to this path")
    ap.add_argument("--json", dest="json_out", help="write raw scan JSON to this path")
    args = ap.parse_args(argv)
    root = Path(args.path)
    if not root.is_dir():
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2
    data = scan(root)
    md = to_markdown(data)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(md + "\n", encoding="utf-8")
    if args.json_out:
        Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json_out).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not args.out:
        print(md)
    else:
        print(f"wrote {args.out} · README: {data['readme']['path'] if data['readme'] else 'none'} · files: {data['file_count']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

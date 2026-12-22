#!/usr/bin/env bash
# readme-refit selftest — builds a tiny fixture repository and exercises all 4 Python tools.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
T="$TMP/fixture"
mkdir -p "$T/assets" "$T/docs"

echo "[1/5] repo_scan.py — reconnaissance brief on a fixture repo"
cat > "$T/package.json" <<'JSON'
{
  "name": "demo-tool",
  "version": "1.2.3",
  "description": "A small CLI demo used by the readme-refit selftest.",
  "license": "MIT",
  "bin": {"demo-tool": "bin/demo.js"},
  "scripts": {"test": "node test.js", "lint": "eslint ."}
}
JSON
printf '# Demo Tool\n\nUse `demo-tool run` to do the thing. See [docs](docs/guide.md).\n\n```bash\nnpm i -g demo-tool\ndemo-tool run --fast\n```\n' > "$T/README.md"
printf 'MIT\n' > "$T/LICENSE"
python3 "$HERE/repo_scan.py" "$T" --out "$TMP/brief.md" --json "$TMP/scan.json" >/dev/null
grep -q 'demo-tool' "$TMP/brief.md" && grep -q 'package.json' "$TMP/brief.md"

echo "[2/5] readme_inventory.py — baseline, pure presentation refit, strict mode, regression detection"
cat > "$T/base.md" <<'MD'
# Demo Tool

A small CLI that formats JSON files in place. Works offline and never uploads content.

[![CI](https://img.shields.io/badge/ci-passing-2F7A63?style=flat-square)](https://example.com/ci)

![Demo screenshot](assets/demo.png)

## Quickstart

Requires Node 20+. Install and run:

```bash
npm i -g demo-tool
demo-tool run --fast data.json
```

Expected output: `formatted 3 files` and exit code `0`.

## Usage

- `--fast` skips backups.
- `--check` exits `1` when changes are needed.

## License

MIT — see [LICENSE](LICENSE).
MD
python3 "$HERE/readme_inventory.py" "$T/base.md" --json "$TMP/baseline.json" --quiet
# pure presentation refit: wrap + add a TOC block, keep all baseline units
python3 - <<PY
from pathlib import Path
s = Path("$T/base.md").read_text()
s = s.replace("## Quickstart", "> Jump to: [Quickstart](#quickstart) · [Usage](#usage)\n\n## Quickstart")
Path("$T/refit.md").write_text(s)
PY
python3 "$HERE/readme_inventory.py" "$T/refit.md" --compare "$TMP/baseline.json" > "$TMP/compare-ok.txt"
grep -q 'CONTENT LOCK: PASS' "$TMP/compare-ok.txt"
if python3 "$HERE/readme_inventory.py" "$T/refit.md" --compare "$TMP/baseline.json" --fail-on-additions >/dev/null; then
  echo "ERROR: strict mode should reject added TOC block" >&2; exit 1
fi
# regression 1: rewording a sentence must fail
sed 's/Works offline and never uploads content./Works offline./' "$T/base.md" > "$T/changed-text.md"
if python3 "$HERE/readme_inventory.py" "$T/changed-text.md" --compare "$TMP/baseline.json" >/dev/null; then
  echo "ERROR: content lock did not catch rewritten sentence" >&2; exit 1
fi
# regression 2: changing a command inside a code block must fail
sed 's/demo-tool run --fast data.json/demo-tool run data.json/' "$T/base.md" > "$T/changed-code.md"
if python3 "$HERE/readme_inventory.py" "$T/changed-code.md" --compare "$TMP/baseline.json" >/dev/null; then
  echo "ERROR: content lock did not catch changed code block" >&2; exit 1
fi
# regression 3: dropping a link must fail
sed 's| — see \[LICENSE\](LICENSE).||' "$T/base.md" > "$T/changed-link.md"
if python3 "$HERE/readme_inventory.py" "$T/changed-link.md" --compare "$TMP/baseline.json" >/dev/null; then
  echo "ERROR: content lock did not catch dropped link" >&2; exit 1
fi

echo "[3/5] check_readme.py — audit a well-structured fixture and a broken one"
# 1x1 png placeholder (valid PNG)
printf 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Wl2n1cAAAAASUVORK5CYII=' | base64 -d > "$T/assets/demo.png"
if ! python3 "$HERE/check_readme.py" "$T/base.md" --type cli --min-score 75 > "$TMP/audit-ok.txt"; then
  echo "ERROR: check_readme.py failed on the clean fixture" >&2; cat "$TMP/audit-ok.txt" >&2; exit 1
fi
grep -q 'SCORE:' "$TMP/audit-ok.txt"
sed 's|](LICENSE)|](missing-file.md)|; s|assets/demo.png|assets/missing-demo.png|' "$T/base.md" > "$T/broken.md"
if python3 "$HERE/check_readme.py" "$T/broken.md" --type cli >/dev/null 2>&1; then
  echo "ERROR: check_readme.py should fail on missing local link/image" >&2; exit 1
fi

echo "[4/5] svg_check.py — all shipped assets and editorial templates"
python3 "$HERE/svg_check.py" "$ROOT/assets" "$ROOT/templates/editorial" > "$TMP/svg.txt"
grep -q '0 error(s)' "$TMP/svg.txt"
cat > "$TMP/opaque.svg" <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 60" role="img" aria-label="opaque test"><title>opaque test</title><rect width="100" height="60" fill="#ffffff"/></svg>
SVG
if python3 "$HERE/svg_check.py" "$TMP/opaque.svg" > "$TMP/opaque.txt" 2>&1; then
  echo "svg_check should reject an opaque full-canvas background" >&2; exit 1
fi
grep -q 'opaque full-canvas background rect' "$TMP/opaque.txt"

echo "[5/5] templates — README skeletons and briefs exist"
for f in README.library.md README.cli.md README.app.md README.dataset-model.md README.research-tool.md \
         refit-brief.template.md illustration-brief.template.md change-report.template.md \
         editorial/editorial-tokens.template.json editorial/adaptive-picture.template.html \
         workflows/readme-checks.yml; do
  test -s "$ROOT/templates/$f" || { echo "missing template: $f" >&2; exit 1; }
done
echo "SELFTEST OK"

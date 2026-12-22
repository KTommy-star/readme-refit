# Change report — `__REPO__`

> Deliverable for a REFIT / DRAFT pass. Lead with **what was preserved**, then what changed, then what needs the maintainer's decision.
> Mode: `REFIT` / `DRAFT` · Date: `__` · Baseline SHA: `__` · Candidate SHA: `__`

## 1. Verdict

- Content lock: **PASS / FAIL** — baseline blocks `__` → candidate `__`; missing `__`; altered `__`; reflowed `__`; added `__`.
- README check: before `__/100` (`__`) → after `__/100` (`__`); FAIL `__` → `__`.
- SVG check: `__ files · __ errors · __ warnings`.
- Real GitHub render: light `__` · dark `__` · 390px `__` · anchors `__`.

## 2. Content preserved (evidence)

- Full report: `docs/content-lock-report.md`
- Baseline JSON: `docs/readme-baseline.json`
- Every original block, code block, URL, image source, inline code token and number is still present: **yes / no**
- Alt changes on existing images (should be none unless approved): `__`

## 3. P0 · Presentation-only changes

| Area | Change | Why |
| --- | --- | --- |
| `__` | `__` | `__` |
| `__` | `__` | `__` |

## 4. P1 · Additions (no original text touched)

| Added item | Type | Placement | Source of truth / reason |
| --- | --- | --- | --- |
| `__` | TOC / heading / illustration / alt / badge / link | `__` | `__` |
| `__` | `__` | `__` | `__` |

## 5. P2 · Approved text edits (must be empty if not approved)

| Location | Before | After | Approval |
| --- | --- | --- | --- |
| `__` | `__` | `__` | `__` |

> If this table is empty, write "None — no baseline text was edited."

## 6. Open items for the maintainer

- [ ] `__` (e.g. install command could not be executed locally; verify on a clean machine)
- [ ] `__` (e.g. screenshot appears outdated; replacement recommended — not changed)
- [ ] `__` (e.g. badge for package registry missing because package name/registry unknown)

## 7. Files changed / added

```text
M README.md
A assets/editorial/…
A docs/readme-baseline.json
A docs/content-lock-report.md
A docs/change-report.md
```

## 8. How to verify locally

```bash
python3 scripts/readme_inventory.py README.md --compare docs/readme-baseline.json
python3 scripts/check_readme.py README.md --type <type>
python3 scripts/svg_check.py assets/editorial
```

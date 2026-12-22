# Refit brief — `__OWNER__/__REPO__`

> Fill this before touching the README. Mode: `REFIT` (default) / `DRAFT` / `AUDIT`.
> REFIT rule: **P0/P1 allowed; P2 needs approval; no silent copy edits.**

## 1. Repository snapshot (from `repo_scan.py`)

- Repo name / one-liner (from repo or maintainer): `__NAME__` — `__ONE_LINER__`
- Repo type: `library / cli / app / dataset / model / research / skill / game / collection / personal`
- Primary readers & jobs (rank 2–3): `__JOB_1__` · `__JOB_2__` · `__JOB_3__`
- Current README: `__FILE__`, `__N__` lines, current score `__/100` (`readme-audit.md` attached?)
- Baseline saved: `docs/readme-baseline.json` · SHA `__`

## 2. Diagnosis (max 4, ordered by impact)

| # | Problem (with line) | Why it hurts the reader | Planned fix (level) |
| --- | --- | --- | --- |
| 1 | `__` | `__` | `P0/P1` |
| 2 | `__` | `__` | `__` |
| 3 | `__` | `__` | `__` |
| 4 | `__` | `__` | `__` |

## 3. Content lock plan

- Existing content that must stay visible & early: `__` (e.g. install, commands, screenshots, license, benchmark table)
- Planned **P0** (presentation only): `__`
- Planned **P1** (additive: TOC, headings, alt, illustrations, real badges): `__`
- **P2 candidates** (need approval BEFORE editing — list here, do not change yet): `__`
- Generated blocks / CI `--check` in this repo: `__none / details__`

## 4. Art direction (optional — design is a bonus, not the main dish)

- Atlas IDs: primary `__` + contrast `__`
- One-sentence direction: `__` (must derive from repo's existing logo/screenshots/theme)
- Existing real visuals to keep untouched: `__`
- New editorial assets (max 1 hero + 2–3 spots): `__`
- Explicitly off-limits: no fake UI, no fake terminal output, no replacing screenshots, no full-screen art above the install path.

## 5. First-screen contract

Within the first ~20–35 lines (desktop 1280×800, mobile 390×844):

- [ ] one H1 + one readable sentence (what & for whom)
- [ ] install / quickstart link or command visible without scrolling past an illustration
- [ ] at most one hero; 2–8 truthful badges or one spec bar
- [ ] primary proof (real screenshot, terminal snippet or code block) not pushed below 2 screens

## 6. Acceptance

- [ ] `readme_inventory.py --compare docs/readme-baseline.json` → `MISSING = 0`
- [ ] All additions are planned P1 and listed; no unapproved P2 edits
- [ ] `check_readme.py` score ≥ baseline; no new FAIL; Quickstart position not worse
- [ ] `svg_check.py` 0 error; light/dark pairs; alt for every image
- [ ] Real GitHub render checked light + dark + 390px; anchors clickable
- [ ] `change-report.md` delivered; open P2/unknowns listed

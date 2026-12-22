# Illustration brief — `__REPO__`

> Optional layer. Fill only after content lock + structure plan are done.
> If you cannot explain why each object is in the picture, delete it.

## 1. Direction

- Atlas IDs: primary `__` + contrast `__` (why these fit the repo): `__`
- One-sentence art direction (metaphor + action): `__`
- Existing brand cues to honour (logo colors, UI accent, terminal theme): `__`
- Recurring motif / character (optional, max 1): `__`

## 2. Palette & type

| Token | Light | Dark | Used for |
| --- | --- | --- | --- |
| paper / card | `#__` | `#__` | hero card, paper objects |
| ink | `#__` | `#__` | outline, display numbers |
| detail | `#__` | `#__` | inner pencil lines on paper (fixed dark) |
| accent A / B / C | `#__` | `#__` | semantic accents (same meaning everywhere) |
| shadow / ground | `#__` | `#__` | offset backing, broken ground strokes |

- Outline: `__` units round cap/join · Inner line: `__` units · Corner radius: `__`
- Outlined type only: **0 live text nodes, 0 font attributes** (or leave all text in Markdown)

## 3. Asset plan

| Asset | File (light / dark) | Canvas | Placement | Message (one idea) | Alt text |
| --- | --- | --- | --- | --- | --- |
| Hero | `assets/editorial/hero.svg` / `-dark.svg` | 1200×`__` | after tagline/badges, before install | `__` | `__` |
| Spot 1 | `__` | 1200×`__` | before `## __` | `__` | `__` |
| Spot 2 | `__` | 1200×`__` | before `## __` | `__` | `__` |
| Spot 3 (optional) | `__` | 1200×`__` | `__` | `__` | `__` |

- Budgets: hero ≤180 KB · each spot ≤60 KB · total new editorial ≤400 KB · no background plates on spots.
- Real screenshots/diagrams already in repo: **kept untouched**; not redrawn. Dark/light pair only for new editorial SVGs.

## 4. Narrative translation (every object earns its place)

| Real repo fact / step | Object in the illustration | Why it belongs |
| --- | --- | --- |
| `__` | `__` | `__` |
| `__` | `__` | `__` |
| `__` | `__` | `__` |

## 5. Guardrails

- [ ] No fake UI, no fake terminal output, no invented metrics/features
- [ ] No real brand logos/trademarks; mascots are original, not lookalikes
- [ ] Art never sits between an install heading and its commands; hero never pushes install below the first screen
- [ ] Colors picked from repo assets + documented above; each color has one meaning
- [ ] Light and dark both readable; generated from a deterministic script (`assets/src/`)

## 6. Verification

```bash
python3 scripts/svg_check.py assets/editorial
grep -c '<text\|font-family' assets/editorial/*.svg     # expect 0 for every file
# render light/dark on white / #0D1117 at 1200 → 880 → 390 and inspect
```

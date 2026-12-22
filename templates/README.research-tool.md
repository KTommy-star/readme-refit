<!--
readme-refit template · Research toolkit / paper companion code
Keep it lighter than a paper project page: what it is, where the paper is, how to reproduce, what is not included.
-->

# [Toolkit name]

**[One sentence: what this code release contains and which paper it accompanies.]**

[![paper](https://img.shields.io/badge/paper-[venue%20year]-B57A2C?style=flat-square)](https://[arxiv-or-doi])
[![license](https://img.shields.io/badge/license-[license]-2F7A63?style=flat-square)](LICENSE)

> Paper: **[Manuscript title]** — [venue / year]. [Project page](https://[project-page]) if one exists.

## What is in this repository

- `[train.py / src/]` — [training or method entry point].
- `[eval.py / scripts/]` — [evaluation scripts and the exact protocol].
- `[configs/]` — [released configuration for the main result].
- [What is NOT included: e.g. raw data, proprietary checkpoints — state it plainly.]

## Environment

```bash
[conda/venv/uv setup commands with real version pins]
```

## Reproduce

```bash
# 1. [Prepare data — link to the official source; do not redistribute restricted data]
# 2. [Run the main result]
# 3. [Evaluate]
```

Expected artifacts: [files / metrics / logs]. [Do not promise numbers you have not reproduced; state what was verified and on which hardware.]

## Results

[Link to the paper table or paste the released table with its caption and protocol. Keep the same numbers and denominators as the manuscript.]

## Notes and limitations

- [Known gaps between this release and the paper, if any.]
- [Hardware/runtime requirements; deterministic seeds.]

## Citation

```bibtex
@[type]{[key], title = {[Title]}, author = {[Authors]}, year = {[Year]}}
```

## License

[Code license + any third-party assets and their licenses.]

<!--
readme-refit template · Self-hosted app / product
The hero should be a REAL screenshot or a clean editorial illustration — never a fake UI mockup.
-->

# [App name]

**[One sentence: what the app lets you do, for which user.]**

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/hero-dark.svg">
    <img src="assets/editorial/hero.svg" alt="[Describe the real screen or editorial illustration and why it matters]" width="100%">
  </picture>
</p>

[![release](https://img.shields.io/badge/version-1.0.0-2563EB?style=flat-square)](https://github.com/[owner]/[repo]/releases)
[![license](https://img.shields.io/badge/license-MIT-172444?style=flat-square)](LICENSE)
[![container](https://img.shields.io/badge/docker-ghcr.io-2F7A63?style=flat-square)](https://github.com/[owner]/[repo]/pkgs/container/[package])

## Quickstart (Docker)

```bash
git clone https://github.com/[owner]/[repo].git
cd [repo]
cp .env.example .env
docker compose up -d
```

Open `http://localhost:[port]`. [What the reader should see first.]

## Features

- **[Verb-led feature]** — [what it does and the limit/scope].
- **[Verb-led feature]** — [what it does and the limit/scope].
- **[Verb-led feature]** — [what it does and the limit/scope].

## Screenshots

[Real screenshots of the current version, each with a one-line takeaway in the caption/alt. Optimise to WebP ≤300 KB.]

## Configuration

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `[ENV_VAR]` | yes / no | `[default]` | [What it controls; never put secrets here.] |

## Data, backup and upgrades

[Where data lives, how to back up, upgrade, and roll back. Include real commands.]

## Security and limitations

- [Authentication model / network exposure / single-tenant or multi-tenant.]
- [What is not production-ready or not supported.]

## License

[License name](LICENSE).

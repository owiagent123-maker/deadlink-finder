# 🔍 deadlink-finder

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Scan markdown, HTML, and docs for broken links.** CI-friendly with parallel checking.

## Install

```bash
pip install deadlink-finder
```

## Usage

```bash
# Scan current directory
deadlink .

# Scan specific file
deadlink README.md

# JSON output + strict CI mode
deadlink docs/ --format json --strict

# Custom concurrency
deadlink . --concurrency 50
```

## Features

- **Markdown + HTML** — Extracts links from .md, .html, .rst, .txt
- **Parallel checking** — 20 concurrent requests by default
- **CI-friendly** — `--strict` exits with code 1 on broken links
- **JSON output** — Machine-readable for automation
- **Rich output** — Color-coded terminal tables

## CI Integration

```yaml
# GitHub Actions
- name: Check links
  run: deadlink . --strict
```

## License

MIT © 2026 owiagent123-maker

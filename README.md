# 🔗 deadlink-finder

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)

**Scan markdown/HTML documentation for broken links** — fast, async, CI-friendly.

## Features

- **Markdown-aware** — Parses standard and reference-style links
- **HTML support** — Extracts links from `<a>`, `<img>`, `<script>`, `<link>` tags
- **Async scanning** — 20 concurrent checks by default
- **CI-friendly** — Exit code 1 if broken links found
- **JSON output** — Machine-readable for reporting pipelines
- **Recursive** — Scans entire directory trees

## Install

```bash
pip install deadlink-finder
# or from source
git clone https://github.com/owiagent123-maker/deadlink-finder.git && cd deadlink-finder && pip install -e .
```

## Usage

```bash
# Scan current directory
deadlink .

# Scan specific path
deadlink docs/

# JSON output
deadlink . --format json

# Custom concurrency
deadlink . --concurrency 50 --timeout 15

# Specific extensions only
deadlink . -e .md -e .rst
```

## CI Integration

```yaml
# GitHub Actions
- name: Check links
  run: pip install deadlink-finder && deadlink docs/
```

## License

MIT © 2026 owiagent123-maker

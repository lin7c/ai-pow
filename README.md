# AI-PoW

### Work, made visible.

Minimalist multi-project AI Proof-of-Work dashboard and local Git work recorder.

[![Tests](https://github.com/lin7c/ai-pow/actions/workflows/tests.yml/badge.svg)](https://github.com/lin7c/ai-pow/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**[Live demo](https://lin7c.github.io/ai-pow/demo/)** · [Scoring specification](docs/METRICS.md) · [Protocol](docs/PROTOCOL-v0.1.md)

[![AI-PoW v2 multi-project dashboard preview](docs/demo/preview.png)](https://lin7c.github.io/ai-pow/demo/)

*Preview uses illustrative multi-project data rendered by the production generator.*

## What it shows

One single-screen view per project group (e.g. `Laintas` across multiple Git repositories), stripped of redundant scores and chart clutter:

1. **Total project token usage** — hero figure with an interactive hover/click Donut chart breaking down token sources (**by model/provider** by default, toggleable to **by repository**).
2. **Project maintenance duration** — true calendar lifespan from the earliest root commit across all repositories in the group, plus active commit days.
3. **Per-repository code volume & effectiveness** — net tracked source lines, cumulative churn (`+add / -del`), and a three-part effectiveness breakdown (**Feature Expansion** / **Normal Evolution** / **Rework**) fusing Git history with AI-PoW pre-commit edit observations.

## Zero source-code exposure

Safe for both offline static hosting and self-hosted server deployment:

- Public snapshots (`aipow-portfolio-v2`) use a strict allowlist containing **numeric aggregates and display aliases only**.
- **Never exported or served**: source code, diffs, file paths, local filesystem paths, commit messages, author identities, or prompts.
- Built-in read-only monitor server (`aipow serve`) serves cached snapshots refreshed in the background, enforces strict CSP / `X-Frame-Options: DENY` / `nosniff` / `no-referrer`, rejects non-GET/HEAD requests, serves no static files from disk, and supports optional Bearer/Basic token auth (`--auth-token` / `AIPOW_TOKEN`).

Python 3.10+ and Git. **Zero third-party runtime dependencies.**

## Quick start

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install "git+https://github.com/lin7c/ai-pow.git"
```

### One-command generation (zero config needed)

Point `aipow` at any folder containing your Git repositories and enable `--scan-agents` to auto-aggregate local token logs from **Claude Code**, **Codex**, **Laintas CLI**, **OpenCode**, and **Antigravity** alongside Git history:

```bash
# Offline zero-dependency single-file HTML
aipow portfolio --dir ~/projects --name MyProduct --scan-agents --html --output ./pow.html --force

# Or start a read-only live monitor server directly
aipow serve --dir ~/projects --name MyProduct --scan-agents --host 127.0.0.1 --port 8765
```

### Multi-project config (optional)

```bash
aipow project add Laintas /path/to/repo-a --name Core
aipow project add Laintas /path/to/repo-b --name Web
aipow project list
aipow portfolio Laintas --scan-agents --html --output ./laintas-pow.html --force
```

### Record pre-commit AI work per repo (optional)

Repositories without `aipow init` still report full Git maintenance duration, code volume, and Git-level expansion/evolution/rework. Initializing a repository fuses pre-commit AI edit survival and `model.usage` events automatically:

```bash
cd /path/to/repo-a
aipow init
aipow claude          # or: aipow run -- your-agent
```

### Hardened server deployment

```bash
# Put behind Nginx/Caddy HTTPS; optional Bearer/Basic auth via AIPOW_TOKEN
AIPOW_TOKEN="your-secret-token" aipow serve --config /etc/ai-pow/projects.json --host 127.0.0.1 --port 8765 --refresh 300
```

## Verification & recording protocol

The underlying hash-chained local recorder, `retention-v2` verification protocol, Claude Code hooks, and `laintas-cli` integration remain fully supported:

```bash
aipow status
aipow seal
aipow verify
aipow export /path/outside/project/commit-proof.jsonl
```

See [docs/PROTOCOL-v0.1.md](docs/PROTOCOL-v0.1.md), [docs/METRICS.md](docs/METRICS.md), and [SECURITY.md](SECURITY.md).

## Develop and test

```bash
git clone https://github.com/lin7c/ai-pow.git
cd ai-pow
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/check_package.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/build_demo.py
node scripts/test_report_browser.cjs
```

## License

[MIT](LICENSE).

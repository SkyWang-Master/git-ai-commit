<div align="center">

# git-ai-commit

**Zero-dependency AI CLI that turns `git diff --staged` into Conventional Commit messages & PR summaries.**

[English](README.md) | [简体中文](README_CN.md)

[![CI](https://github.com/SkyWang-Master/git-ai-commit/actions/workflows/ci.yml/badge.svg)](https://github.com/SkyWang-Master/git-ai-commit/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

</div>

---

## Why `git-ai-commit`?

- **Zero external dependencies**: Powered purely by the Python standard library — installs in 2 seconds anywhere.
- **Any OpenAI-compatible model**: Works with OpenAI, DeepSeek, Kimi, Qwen, SiliconFlow, and local Ollama.
- **Offline smart fallback**: Works even without an API key using `--offline`.
- **Commit & PR modes**: Generate clean Conventional Commits (`feat:`, `fix:`, `docs:`) or full Markdown PR summaries (`--pr`).
- **Bilingual output**: Switch between English (`--lang en`) and Chinese (`--lang zh`).

## Quick Start

### 1. Install

```bash
git clone https://github.com/SkyWang-Master/git-ai-commit.git
cd git-ai-commit
pip install -e .
```

### 2. Choose Your Mode (API or Subscription / Offline)

- **Have an API key** (OpenAI, DeepSeek, Kimi, Ollama, etc.):
  ```bash
  export OPENAI_API_KEY="sk-..."
  # Optional for DeepSeek / Ollama / custom providers:
  export OPENAI_BASE_URL="https://api.deepseek.com/v1"
  export OPENAI_MODEL="deepseek-chat"
  ```
- **Using a subscription plan (e.g., Antigravity, Codex, Cursor) without a standalone API key** — or hitting a `401` error from an old environment variable? Simply pass **`--offline`** for instant, zero-cost local generation!

### 3. Run (Pick Only What You Need)

**Commit-only workflow** (does not touch PRs):
```bash
git add .
git-ai-commit                  # Preview commit message (English)
git-ai-commit --lang zh        # Preview commit message (Chinese)
git-ai-commit --offline        # Offline mode (no API key needed)
git-ai-commit --commit         # Generate and run `git commit` directly
```

**Optional PR summary workflow** (only when you need a PR description):
```bash
git-ai-commit --pr             # Generate a Markdown PR summary (English)
git-ai-commit --pr --lang zh   # Generate a Markdown PR summary (Chinese)
```

## Contributing

Issues and Pull Requests are very welcome! If this tool saves you time, please consider giving it a **Star** ⭐.

## License

[MIT](LICENSE)

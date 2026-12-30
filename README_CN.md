<div align="center">

# git-ai-commit

**零依赖 AI 命令行工具：读取 `git diff --staged`，一键生成规范 Commit 信息与 PR 总结。**

[English](README.md) | [简体中文](README_CN.md)

[![CI](https://github.com/SkyWang-Master/git-ai-commit/actions/workflows/ci.yml/badge.svg)](https://github.com/SkyWang-Master/git-ai-commit/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

</div>

---

## 核心亮点

- **零第三方依赖**：纯 Python 标准库实现，Windows / macOS / Linux 秒装即用。
- **兼容所有 OpenAI 格式模型**：支持 OpenAI、DeepSeek、Kimi、通义千问、硅基流动及本地 Ollama。
- **支持离线模式**：不配 API Key 也能通过 `--offline` 本地智能生成规范提交信息。
- **支持 Commit 与 PR 双模式**：既能生成 `feat:` / `fix:` / `docs:` 规范提交，也能用 `--pr` 一键生成 PR 变更摘要。
- **中英双语切换**：`--lang zh` / `--lang en` 随时切换输出语言。

## 3 步快速上手

### 1. 安装

```bash
git clone https://github.com/SkyWang-Master/git-ai-commit.git
cd git-ai-commit
pip install -e .
```

### 2. 配置大模型 API（可选）

```powershell
# PowerShell 示例（支持 DeepSeek / OpenAI / 本地 Ollama 等）
$env:OPENAI_API_KEY="你的API_KEY"
$env:OPENAI_BASE_URL="https://api.deepseek.com/v1"
$env:OPENAI_MODEL="deepseek-chat"
```

*（暂时不配 API Key 也没关系，会自动切换为本地离线智能模式！）*

### 3. 一键使用

```powershell
git add .
git-ai-commit --lang zh          # 生成中文规范提交信息
git-ai-commit --lang en          # 生成英文规范提交信息
git-ai-commit --commit           # 生成并自动执行 git commit
git-ai-commit --pr --lang zh     # 一键生成中文 PR 变更摘要
git-ai-commit --offline          # 强制使用本地离线模式
```

## 欢迎贡献

欢迎提交 Issue 和 Pull Request！如果这个小工具帮到了你，欢迎点个 **Star** ⭐ 支持一下！

## 开源协议

[MIT](LICENSE)

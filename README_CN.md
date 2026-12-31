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
- **升级版智能离线模式**：自动识别 `docs` / `ci` / `test` / `chore` / `fix` / `refactor` / `feat`，并统计增删行数（`+X / -Y`）。
- **交互式确认（`-i`）**：预览提交信息后按 `y` 提交、`e` 现场微调、`n` 取消。
- **Commit 与 PR 完全独立**：可只用于本地提交；需要时再加 `--pr`（及可选 `--create-pr` 配合 `gh` CLI 一键发 PR）。
- **中英双语切换**：`--lang zh` / `--lang en` 随时切换输出语言。

## 3 步快速上手

### 1. 安装

```bash
git clone https://github.com/SkyWang-Master/git-ai-commit.git
cd git-ai-commit
pip install -e .
```

### 2. 选择使用模式（API 模式 或 订阅套餐/离线模式）

- **有独立 API Key**（支持 OpenAI、DeepSeek、Kimi、硅基流动、本地 Ollama 等）：
  ```powershell
  $env:OPENAI_API_KEY="你的API_KEY"
  # 使用 DeepSeek / 其他兼容接口时按需配置：
  $env:OPENAI_BASE_URL="https://api.deepseek.com/v1"
  $env:OPENAI_MODEL="deepseek-chat"
  ```
- **使用 Antigravity / Codex / Cursor 等订阅制套餐（没有单独 API Key）**，或者电脑里残留旧 Key 遇到 `401` 报错？直接加 **`--offline`** 参数即可零成本本地运行！

### 3. 按需使用（Commit 与 PR 完全独立，互不干扰）

**只做 Commit 提交**（不影响、不涉及 PR）：
```powershell
git add .
git-ai-commit --lang zh              # 预览中文规范提交信息
git-ai-commit --offline --lang zh -i # 交互模式：[y] 提交 / [e] 修改 / [n] 取消
git-ai-commit --offline --commit     # 生成并直接自动执行 git commit
```

**需要写 PR 总结时（可选）**：
```powershell
git-ai-commit --pr --lang zh             # 生成带 +X/-Y 行数统计的中文 PR 摘要
git-ai-commit --pr --offline --lang zh   # 离线生成中文 PR 摘要
git-ai-commit --pr --create-pr           # 可选：配合 GitHub CLI (`gh`) 直接创建 PR
```

## 欢迎贡献

欢迎提交 Issue 和 Pull Request！如果这个小工具帮到了你，欢迎点个 **Star** ⭐ 支持一下！

## 开源协议

[MIT](LICENSE)

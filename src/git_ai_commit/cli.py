"""Zero-dependency CLI for generating Conventional Commits and PR summaries from git diff."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Sequence

from . import __version__

DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-4o-mini"
MAX_DIFF_CHARS = 12000

CONFIG_FILENAMES = {
    ".gitignore",
    "pyproject.toml",
    "package.json",
    "license",
    "makefile",
    "dockerfile",
}
CONFIG_EXTENSIONS = (".toml", ".yaml", ".yml", ".json", ".ini", ".cfg")


def run_git(args: Sequence[str], cwd: str | None = None) -> subprocess.CompletedProcess[str]:
    """Run a git command and return the completed process."""
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def get_staged_diff(cwd: str | None = None) -> str:
    """Return the staged git diff (`git diff --staged`)."""
    result = run_git(["diff", "--staged"], cwd=cwd)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "Failed to run `git diff --staged`.")
    return result.stdout


def get_staged_files(cwd: str | None = None) -> list[str]:
    """Return the list of staged file paths."""
    result = run_git(["diff", "--staged", "--name-only"], cwd=cwd)
    if result.returncode != 0:
        return []
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def count_diff_lines(diff_text: str) -> tuple[int, int]:
    """Count added and deleted lines from unified git diff text."""
    added = 0
    deleted = 0
    for line in diff_text.splitlines():
        if line.startswith(("+++", "---")):
            continue
        if line.startswith("+"):
            added += 1
        elif line.startswith("-"):
            deleted += 1
    return added, deleted


def _is_config_file(path_str: str) -> bool:
    name = Path(path_str).name.lower()
    return name in CONFIG_FILENAMES or name.endswith(CONFIG_EXTENSIONS)


def build_offline_commit(files: Sequence[str], diff_text: str, lang: str = "en") -> str:
    """Generate a clean Conventional Commit message locally without calling an API."""
    if not files:
        return "chore: update repository files" if lang == "en" else "chore: 更新仓库文件"

    lower_files = [f.lower() for f in files]
    lower_diff = diff_text.lower()

    if all(f.endswith((".md", ".txt", ".rst")) for f in lower_files):
        commit_type = "docs"
    elif all(".github/workflows" in f for f in lower_files):
        commit_type = "ci"
    elif all("test" in f for f in lower_files):
        commit_type = "test"
    elif all(_is_config_file(f) for f in lower_files):
        commit_type = "chore"
    elif "fix" in lower_diff or "bug" in lower_diff:
        commit_type = "fix"
    elif "refactor" in lower_diff:
        commit_type = "refactor"
    else:
        commit_type = "feat"

    target = Path(files[0]).name if len(files) == 1 else f"{len(files)} files"
    if lang == "zh":
        target_zh = Path(files[0]).name if len(files) == 1 else f"{len(files)} 个文件"
        return f"{commit_type}: 更新 {target_zh}"
    return f"{commit_type}: update {target}"


def build_offline_pr_summary(
    files: Sequence[str], diff_text: str = "", lang: str = "en"
) -> str:
    """Generate a concise PR summary locally with diff line stats."""
    file_bullets = "\n".join(f"- `{f}`" for f in files) if files else "- (no staged files)"
    added, deleted = count_diff_lines(diff_text)
    if lang == "zh":
        return (
            "## 变更摘要\n\n"
            f"本次更新共涉及 **{len(files)}** 个文件（`+{added}` / `-{deleted}` 行）：\n"
            f"{file_bullets}\n\n"
            "## 测试清单\n"
            "- [ ] 本地运行测试通过"
        )
    return (
        "## Summary\n\n"
        f"Updated **{len(files)}** file(s) (`+{added}` / `-{deleted}` lines):\n"
        f"{file_bullets}\n\n"
        "## Checklist\n"
        "- [ ] Local tests pass"
    )


def call_llm(
    diff_text: str,
    *,
    mode: str = "commit",
    lang: str = "en",
    api_key: str | None = None,
    base_url: str | None = None,
    model: str | None = None,
    timeout: int = 30,
) -> str:
    """Call an OpenAI-compatible Chat Completions endpoint using Python stdlib only."""
    key = api_key or os.getenv("OPENAI_API_KEY", "").strip()
    if not key:
        raise ValueError("OPENAI_API_KEY is not set. Set it or pass --offline.")

    endpoint = (base_url or os.getenv("OPENAI_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
    chosen_model = model or os.getenv("OPENAI_MODEL") or DEFAULT_MODEL
    lang_label = "Chinese (简体中文)" if lang == "zh" else "English"

    if mode == "pr":
        system_prompt = (
            "You are a senior software engineer. Write a concise, clear Pull Request "
            f"description in {lang_label} with Markdown sections: ## Summary and ## Changes."
        )
    else:
        system_prompt = (
            "You are a senior software engineer. Generate ONE concise Conventional Commit "
            f"message (e.g., feat: ..., fix: ..., docs: ..., refactor: ...) in {lang_label}. "
            "Output ONLY the commit message line without quotes or markdown fences."
        )

    trimmed_diff = diff_text[:MAX_DIFF_CHARS]
    payload = {
        "model": chosen_model,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Git diff:\n{trimmed_diff}"},
        ],
    }

    req = urllib.request.Request(
        f"{endpoint}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"API error ({exc.code}): {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error: {exc.reason}") from exc

    choices = body.get("choices") or []
    if not choices:
        raise RuntimeError("API returned no choices.")
    return str(choices[0]["message"]["content"]).strip().strip("`").strip()


def interactive_confirm(message: str, lang: str = "en") -> str | None:
    """Prompt user to confirm [y], edit [e], or cancel [n] before committing."""
    prompt_text = (
        "\n确认提交？[y] 提交 / [e] 修改后提交 / [n] 取消: "
        if lang == "zh"
        else "\nProceed with commit? [y] commit / [e] edit / [n] cancel: "
    )
    choice = input(prompt_text).strip().lower()
    if choice in ("y", "yes"):
        return message
    if choice in ("e", "edit"):
        edit_prompt = "输入新的提交信息: " if lang == "zh" else "Enter new commit message: "
        edited = input(edit_prompt).strip()
        return edited if edited else None
    return None


def create_github_pr(body: str) -> int:
    """Create a GitHub Pull Request via `gh pr create` if GitHub CLI is available."""
    if not shutil.which("gh"):
        print(
            "Error: GitHub CLI (`gh`) is not installed. Install it from https://cli.github.com/ "
            "or copy the PR summary above into GitHub manually.",
            file=sys.stderr,
        )
        return 1

    proc = subprocess.run(
        ["gh", "pr", "create", "--fill", "--body", body],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.returncode != 0:
        print(proc.stderr.strip() or "Failed to create PR via `gh`.", file=sys.stderr)
        return proc.returncode
    if proc.stdout.strip():
        print(proc.stdout.strip())
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="git-ai-commit",
        description="Turn staged `git diff` into Conventional Commits or PR summaries.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument(
        "--lang",
        choices=["en", "zh"],
        default="en",
        help="Language for the generated message (default: en).",
    )
    parser.add_argument(
        "--pr",
        action="store_true",
        help="Generate a Pull Request summary instead of a single commit message.",
    )
    parser.add_argument(
        "--create-pr",
        action="store_true",
        help="Optionally create a PR via GitHub CLI (`gh`) when used with --pr.",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Use local rule-based generation without calling an external LLM API.",
    )
    parser.add_argument(
        "--commit",
        action="store_true",
        help="Run `git commit -m <message>` automatically after generating.",
    )
    parser.add_argument(
        "-i",
        "--interactive",
        action="store_true",
        help="Preview the commit message and confirm [y], edit [e], or cancel [n].",
    )
    parser.add_argument("--model", default=None, help="Override OPENAI_MODEL.")
    parser.add_argument("--base-url", default=None, help="Override OPENAI_BASE_URL.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        diff_text = get_staged_diff()
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if not diff_text.strip():
        print("No staged changes found. Run `git add <file>` first.", file=sys.stderr)
        return 1

    files = get_staged_files()
    use_offline = args.offline or not os.getenv("OPENAI_API_KEY", "").strip()

    try:
        if use_offline:
            if not args.offline:
                print("[Info] OPENAI_API_KEY not set — using offline smart mode.", file=sys.stderr)
            result = (
                build_offline_pr_summary(files, diff_text=diff_text, lang=args.lang)
                if args.pr
                else build_offline_commit(files, diff_text, lang=args.lang)
            )
        else:
            result = call_llm(
                diff_text,
                mode="pr" if args.pr else "commit",
                lang=args.lang,
                base_url=args.base_url,
                model=args.model,
            )
    except (RuntimeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        print(
            "Hint: Using a subscription tool (e.g. Antigravity, Codex, Cursor) without a "
            "standalone API key, or seeing a 401 error? Re-run with `--offline`.",
            file=sys.stderr,
        )
        return 1

    print(result)

    if args.pr:
        if args.create_pr:
            return create_github_pr(result)
        return 0

    final_message: str | None = None
    if args.interactive:
        final_message = interactive_confirm(result, lang=args.lang)
        if not final_message:
            print("Commit cancelled." if args.lang == "en" else "已取消提交。")
            return 0
    elif args.commit:
        final_message = result

    if final_message:
        commit_proc = run_git(["commit", "-m", final_message])
        if commit_proc.returncode != 0:
            print(commit_proc.stderr.strip(), file=sys.stderr)
            return commit_proc.returncode
        print(commit_proc.stdout.strip())

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

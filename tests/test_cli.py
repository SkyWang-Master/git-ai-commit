import unittest
from unittest.mock import MagicMock, patch

from git_ai_commit.cli import (
    build_offline_commit,
    build_offline_pr_summary,
    build_parser,
    count_diff_lines,
    create_github_pr,
    main,
)


class TestGitAiCommit(unittest.TestCase):
    def test_count_diff_lines(self) -> None:
        diff = "--- a/app.py\n+++ b/app.py\n@@ -1,2 +1,3 @@\n-old\n+new1\n+new2\n context\n"
        self.assertEqual(count_diff_lines(diff), (2, 1))

    def test_offline_commit_docs_en(self) -> None:
        msg = build_offline_commit(["README.md"], "+hello", lang="en")
        self.assertEqual(msg, "docs: update README.md")

    def test_offline_commit_docs_zh(self) -> None:
        msg = build_offline_commit(["README.md"], "+hello", lang="zh")
        self.assertEqual(msg, "docs: 更新 README.md")

    def test_offline_commit_ci(self) -> None:
        msg = build_offline_commit([".github/workflows/ci.yml"], "+name: CI", lang="en")
        self.assertEqual(msg, "ci: update ci.yml")

    def test_offline_commit_chore_config(self) -> None:
        msg = build_offline_commit(["pyproject.toml"], "+version = '0.2.0'", lang="en")
        self.assertEqual(msg, "chore: update pyproject.toml")

    def test_offline_commit_fix(self) -> None:
        msg = build_offline_commit(["src/app.py"], "+# fix crash bug", lang="en")
        self.assertEqual(msg, "fix: update app.py")

    def test_offline_commit_refactor(self) -> None:
        msg = build_offline_commit(["src/app.py"], "+# refactor helper", lang="en")
        self.assertEqual(msg, "refactor: update app.py")

    def test_offline_commit_multiple_files(self) -> None:
        msg = build_offline_commit(["src/a.py", "src/b.py"], "+print(1)", lang="en")
        self.assertEqual(msg, "feat: update 2 files")

    def test_offline_pr_summary_with_stats(self) -> None:
        diff = "+++ b/src/cli.py\n+line1\n+line2\n-old\n"
        summary = build_offline_pr_summary(["src/cli.py"], diff_text=diff, lang="en")
        self.assertIn("## Summary", summary)
        self.assertIn("`+2` / `-1`", summary)
        self.assertIn("`src/cli.py`", summary)

    def test_parser_defaults(self) -> None:
        args = build_parser().parse_args([])
        self.assertEqual(args.lang, "en")
        self.assertFalse(args.pr)
        self.assertFalse(args.create_pr)
        self.assertFalse(args.offline)
        self.assertFalse(args.commit)
        self.assertFalse(args.interactive)

    @patch("git_ai_commit.cli.get_staged_diff", return_value="")
    def test_main_no_staged_changes(self, _mock_diff) -> None:
        code = main(["--offline"])
        self.assertEqual(code, 1)

    @patch("git_ai_commit.cli.get_staged_files", return_value=["README.md"])
    @patch("git_ai_commit.cli.get_staged_diff", return_value="+hello")
    def test_main_offline_success(self, _mock_diff, _mock_files) -> None:
        code = main(["--offline", "--lang", "en"])
        self.assertEqual(code, 0)

    @patch("builtins.input", side_effect=["e", "docs: custom commit title"])
    @patch("git_ai_commit.cli.run_git")
    @patch("git_ai_commit.cli.get_staged_files", return_value=["README.md"])
    @patch("git_ai_commit.cli.get_staged_diff", return_value="+hello")
    def test_main_interactive_edit_and_commit(
        self, _mock_diff, _mock_files, mock_run_git, _mock_input
    ) -> None:
        mock_run_git.return_value = MagicMock(returncode=0, stdout="[main] committed", stderr="")
        code = main(["--offline", "-i"])
        self.assertEqual(code, 0)
        mock_run_git.assert_called_once_with(["commit", "-m", "docs: custom commit title"])

    @patch("builtins.input", return_value="n")
    @patch("git_ai_commit.cli.run_git")
    @patch("git_ai_commit.cli.get_staged_files", return_value=["README.md"])
    @patch("git_ai_commit.cli.get_staged_diff", return_value="+hello")
    def test_main_interactive_cancel(
        self, _mock_diff, _mock_files, mock_run_git, _mock_input
    ) -> None:
        code = main(["--offline", "-i"])
        self.assertEqual(code, 0)
        mock_run_git.assert_not_called()

    @patch("git_ai_commit.cli.shutil.which", return_value=None)
    def test_create_github_pr_missing_gh(self, _mock_which) -> None:
        self.assertEqual(create_github_pr("## Summary"), 1)

    @patch.dict("os.environ", {"OPENAI_API_KEY": "sk-invalid"})
    @patch("git_ai_commit.cli.call_llm", side_effect=RuntimeError("API error (401)"))
    @patch("git_ai_commit.cli.get_staged_files", return_value=["README.md"])
    @patch("git_ai_commit.cli.get_staged_diff", return_value="+hello")
    def test_main_api_error_prints_offline_hint(self, _d, _f, _llm) -> None:
        code = main(["--lang", "en"])
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()

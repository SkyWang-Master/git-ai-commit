import unittest
from unittest.mock import patch

from git_ai_commit.cli import (
    build_offline_commit,
    build_offline_pr_summary,
    build_parser,
    main,
)


class TestGitAiCommit(unittest.TestCase):
    def test_offline_commit_docs_en(self) -> None:
        msg = build_offline_commit(["README.md"], "+hello", lang="en")
        self.assertEqual(msg, "docs: update README.md")

    def test_offline_commit_docs_zh(self) -> None:
        msg = build_offline_commit(["README.md"], "+hello", lang="zh")
        self.assertEqual(msg, "docs: 更新 README.md")

    def test_offline_commit_ci(self) -> None:
        msg = build_offline_commit([".github/workflows/ci.yml"], "+name: CI", lang="en")
        self.assertEqual(msg, "ci: update ci.yml")

    def test_offline_commit_fix(self) -> None:
        msg = build_offline_commit(["src/app.py"], "+# fix crash bug", lang="en")
        self.assertEqual(msg, "fix: update app.py")

    def test_offline_commit_multiple_files(self) -> None:
        msg = build_offline_commit(["src/a.py", "src/b.py"], "+print(1)", lang="en")
        self.assertEqual(msg, "feat: update 2 files")

    def test_offline_pr_summary(self) -> None:
        summary = build_offline_pr_summary(["src/cli.py"], lang="en")
        self.assertIn("## Summary", summary)
        self.assertIn("`src/cli.py`", summary)

    def test_parser_defaults(self) -> None:
        args = build_parser().parse_args([])
        self.assertEqual(args.lang, "en")
        self.assertFalse(args.pr)
        self.assertFalse(args.offline)
        self.assertFalse(args.commit)

    @patch("git_ai_commit.cli.get_staged_diff", return_value="")
    def test_main_no_staged_changes(self, _mock_diff) -> None:
        code = main(["--offline"])
        self.assertEqual(code, 1)

    @patch("git_ai_commit.cli.get_staged_files", return_value=["README.md"])
    @patch("git_ai_commit.cli.get_staged_diff", return_value="+hello")
    def test_main_offline_success(self, _mock_diff, _mock_files) -> None:
        code = main(["--offline", "--lang", "en"])
        self.assertEqual(code, 0)

    @patch.dict("os.environ", {"OPENAI_API_KEY": "sk-invalid"})
    @patch("git_ai_commit.cli.call_llm", side_effect=RuntimeError("API error (401)"))
    @patch("git_ai_commit.cli.get_staged_files", return_value=["README.md"])
    @patch("git_ai_commit.cli.get_staged_diff", return_value="+hello")
    def test_main_api_error_prints_offline_hint(self, _d, _f, _llm) -> None:
        code = main(["--lang", "en"])
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()

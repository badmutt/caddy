import tempfile
import unittest
from pathlib import Path

from caddy.validate import validate_task


class ValidateTests(unittest.TestCase):
    def test_missing_task_json_is_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            task, issues = validate_task(Path(tmp))
            self.assertIsNone(task)
            self.assertTrue(any(i.level == "error" for i in issues))

    def test_invalid_forbidden_regex_is_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            repo.mkdir()
            (root / "ISSUE.md").write_text("fix it")
            (root / "task.json").write_text('''{
                "task_id": "bad-regex",
                "repo_dir": "repo",
                "instructions_file": "ISSUE.md",
                "token_budget": 100,
                "timeout_seconds": 30,
                "forbidden_patterns": ["["]
            }''')
            _, issues = validate_task(root)
            self.assertTrue(any(i.level == "error" and "Invalid forbidden_patterns" in i.message for i in issues))


class BaselineHiddenValidationTests(unittest.TestCase):
    def test_starter_hidden_pass_is_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            repo.mkdir()
            (root / "ISSUE.md").write_text("fix it")
            (root / "evaluator" / "hidden_tests").mkdir(parents=True)
            (root / "task.json").write_text('''{
                "task_id": "baseline-pass",
                "repo_dir": "repo",
                "instructions_file": "ISSUE.md",
                "token_budget": 100,
                "timeout_seconds": 30,
                "hidden_commands": ["{python} -S -c 'raise SystemExit(0)'"]
            }''')
            _, issues = validate_task(root)
            self.assertTrue(any(
                i.level == "error" and "Starter repo receives hidden-test credit" in i.message
                for i in issues
            ))

    def test_starter_hidden_fail_is_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            repo.mkdir()
            (root / "ISSUE.md").write_text("fix it")
            (root / "evaluator" / "hidden_tests").mkdir(parents=True)
            (root / "task.json").write_text('''{
                "task_id": "baseline-fail",
                "repo_dir": "repo",
                "instructions_file": "ISSUE.md",
                "token_budget": 100,
                "timeout_seconds": 30,
                "hidden_commands": ["{python} -S -c 'raise SystemExit(1)'"]
            }''')
            _, issues = validate_task(root)
            self.assertFalse(any(
                i.level == "error" and "Starter repo receives hidden-test credit" in i.message
                for i in issues
            ))


if __name__ == "__main__":
    unittest.main()

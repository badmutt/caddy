import unittest

from caddy.scoring import code_score, efficiency_score, forbidden_path_violation, patch_line_count, quality_score


class ScoringTests(unittest.TestCase):
    def test_efficiency_score_rewards_fewer_tokens(self):
        efficient = efficiency_score(90, task_budget=100_000, actual_tokens=50_000)
        expensive = efficiency_score(90, task_budget=100_000, actual_tokens=200_000)
        self.assertGreater(efficient, expensive)

    def test_code_score_disqualified_zeroes(self):
        self.assertEqual(
            code_score(hidden_score=1, public_score=1, static_score=1, quality=1, disqualified=True),
            0,
        )

    def test_forbidden_path_violation(self):
        self.assertEqual(
            forbidden_path_violation(["tests/test_x.py", "src/x.py"], ["tests/"]),
            ["tests/test_x.py"],
        )

    def test_patch_line_count_ignores_file_headers(self):
        patch = """diff --git a/a.py b/a.py
--- a/a.py
+++ b/a.py
@@ -1 +1 @@
-old
+new
"""
        self.assertEqual(patch_line_count(patch), 2)

    def test_empty_patch_gets_no_quality_credit(self):
        score, details = quality_score(
            patch_text="",
            changed_files=[],
            max_patch_lines=100,
            max_changed_files=5,
        )
        self.assertEqual(score, 0.0)
        self.assertTrue(details["empty_patch"])

    def test_invalid_regex_is_not_agent_penalty(self):
        score, details = quality_score(
            patch_text="diff --git a/src/x.py b/src/x.py\n+print('ok')\n",
            changed_files=["src/x.py"],
            max_patch_lines=100,
            max_changed_files=5,
            forbidden_patterns=["["],
        )
        self.assertGreater(score, 0.0)
        self.assertEqual(details["invalid_forbidden_patterns"], ["["])


if __name__ == "__main__":
    unittest.main()

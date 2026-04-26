import json
import tempfile
import unittest
from pathlib import Path

from caddy.leaderboard import build_leaderboard, load_corpus_quality


class LeaderboardTests(unittest.TestCase):
    def _write_result(self, path: Path, *, agent: str = "agent-a", code: float = 90, efficiency: float = 120) -> None:
        path.write_text(json.dumps({
            "agent": agent,
            "wall_time_seconds": 1.0,
            "token_summary": {"cost_usd": 0.1, "models_used": ["m"]},
            "evaluation": {
                "task_id": "t1",
                "language": "python",
                "task_type": "bug_fix",
                "difficulty": "easy",
                "code_score": code,
                "efficiency_score": efficiency,
                "actual_tokens": 1000,
                "disqualified": False,
                "component_scores": {"hidden": 1, "public": 1, "static": 1, "quality": 1}
            }
        }), encoding="utf-8")

    def test_build_leaderboard_groups_by_agent(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "result.json"
            self._write_result(path)
            board = build_leaderboard([path], tasks_dir=None)
            self.assertEqual(board["agent_leaderboard_by_code"][0]["agent"], "agent-a")
            self.assertEqual(board["agent_leaderboard_by_code"][0]["task_count"], 1)

    def test_leaderboard_includes_provisional_composite(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "result.json"
            self._write_result(path, code=80, efficiency=100)
            board = build_leaderboard([path], tasks_dir=None, corpus_quality={
                "corpus_version": "test",
                "task_count": 1,
                "provisional": True,
                "caveat": "test caveat",
            })
            agent = board["agent_leaderboard_by_caddy_composite"][0]
            self.assertEqual(board["schema_version"], "1.1")
            self.assertEqual(board["corpus_quality"]["caveat"], "test caveat")
            self.assertEqual(agent["caddy_composite_score"], 65.0)
            self.assertEqual(agent["caddy_composite_status"], "provisional")
            self.assertIn("formula", board["caddy_composite_definition"])

    def test_load_corpus_quality_prefers_metadata_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tasks = root / "tasks"
            tasks.mkdir()
            (root / "corpus_quality.json").write_text(json.dumps({
                "corpus_version": "corpus-x",
                "task_count": 32,
                "single_assertion_hidden_tasks": 14,
                "provisional": True,
                "caveat": "carry this caveat",
            }), encoding="utf-8")
            quality = load_corpus_quality(tasks)
            self.assertEqual(quality["corpus_version"], "corpus-x")
            self.assertEqual(quality["single_assertion_hidden_tasks"], 14)
            self.assertEqual(quality["caveat"], "carry this caveat")


if __name__ == "__main__":
    unittest.main()

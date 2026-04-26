import json
import tempfile
import unittest
from pathlib import Path

from caddy.tokens import read_token_log, sign_event


class TokenTests(unittest.TestCase):
    def test_read_token_log(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "run_log.ndjson"
            path.write_text(json.dumps({
                "event": "model_call",
                "model": "m",
                "input_tokens": 10,
                "output_tokens": 2,
                "reasoning_tokens": 3,
                "tool_result_tokens_sent_to_model": 5,
                "billable_tokens": 12,
                "cost_usd": 0.01,
            }) + "\n")
            summary = read_token_log(path)
            self.assertEqual(summary.actual_tokens, 20)
            self.assertEqual(summary.billable_tokens, 12)
            self.assertEqual(summary.models_used, ["m"])

    def test_signature_verification_counts_bad_and_unsigned_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "run_log.ndjson"
            signed = {
                "event": "model_call",
                "model": "m",
                "input_tokens": 1,
                "output_tokens": 2,
                "reasoning_tokens": 0,
                "tool_result_tokens_sent_to_model": 0,
            }
            signed["signature"] = sign_event(signed, "secret")
            bad = dict(signed)
            bad["input_tokens"] = 99
            unsigned = {"event": "model_call", "model": "m", "input_tokens": 1, "output_tokens": 1}
            path.write_text("\n".join(json.dumps(x) for x in [signed, bad, unsigned]) + "\n")
            summary = read_token_log(path, signature_secret="secret")
            self.assertEqual(summary.bad_signatures, 1)
            self.assertEqual(summary.unsigned_lines, 1)
            self.assertEqual(summary.model_calls, 3)


if __name__ == "__main__":
    unittest.main()

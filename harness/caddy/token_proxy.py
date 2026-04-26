from __future__ import annotations

from pathlib import Path
from typing import Any
import json
import os
import time

from .tokens import sign_event


def approx_tokens(text: str) -> int:
    """Cheap fallback estimate when a provider does not return token counts."""
    return max(1, (len(text) + 3) // 4)


class TokenLogWriter:
    """Append-only NDJSON token log writer for agent adapters.

    For a serious tournament, set CADDY_TOKEN_SECRET in the runner and
    require signed log lines from a trusted model gateway. This helper can sign
    events when a secret is supplied, but a local agent can still bypass it.
    """

    def __init__(self, path: str | Path, *, signature_secret: str | None = None):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.signature_secret = signature_secret or os.environ.get("CADDY_TOKEN_SECRET")

    def write(self, event: dict[str, Any]) -> None:
        event = dict(event)
        event.setdefault("timestamp", time.time())
        if self.signature_secret:
            event["signature"] = sign_event(event, self.signature_secret)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event, sort_keys=True) + "\n")

    def model_call(
        self,
        *,
        model: str,
        input_tokens: int,
        output_tokens: int,
        reasoning_tokens: int = 0,
        tool_result_tokens_sent_to_model: int = 0,
        billable_tokens: int = 0,
        cost_usd: float = 0.0,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        self.write({
            "event": "model_call",
            "model": model,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "reasoning_tokens": reasoning_tokens,
            "tool_result_tokens_sent_to_model": tool_result_tokens_sent_to_model,
            "billable_tokens": billable_tokens,
            "cost_usd": cost_usd,
            "metadata": metadata or {},
        })

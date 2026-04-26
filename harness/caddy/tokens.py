from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
import hashlib
import hmac
import json

TOKEN_FIELDS = (
    "input_tokens",
    "output_tokens",
    "reasoning_tokens",
    "tool_result_tokens_sent_to_model",
)


@dataclass
class TokenSummary:
    actual_tokens: int = 0
    billable_tokens: int = 0
    cost_usd: float = 0.0
    model_calls: int = 0
    malformed_lines: int = 0
    bad_signatures: int = 0
    unsigned_lines: int = 0
    models_used: list[str] | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "actual_tokens": self.actual_tokens,
            "billable_tokens": self.billable_tokens,
            "cost_usd": round(self.cost_usd, 8),
            "model_calls": self.model_calls,
            "malformed_lines": self.malformed_lines,
            "bad_signatures": self.bad_signatures,
            "unsigned_lines": self.unsigned_lines,
            "models_used": self.models_used or [],
        }


def canonical_json(data: dict[str, Any]) -> str:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sign_event(event: dict[str, Any], secret: str) -> str:
    payload = dict(event)
    payload.pop("signature", None)
    return hmac.new(secret.encode("utf-8"), canonical_json(payload).encode("utf-8"), hashlib.sha256).hexdigest()


def verify_event_signature(event: dict[str, Any], secret: str) -> bool:
    signature = event.get("signature")
    if not isinstance(signature, str):
        return False
    return hmac.compare_digest(signature, sign_event(event, secret))


def read_token_log(path: str | Path, *, signature_secret: str | None = None) -> TokenSummary:
    path = Path(path)
    summary = TokenSummary(models_used=[])
    models: set[str] = set()
    if not path.exists():
        return summary

    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            summary.malformed_lines += 1
            continue

        if signature_secret:
            if "signature" not in event:
                summary.unsigned_lines += 1
            elif not verify_event_signature(event, signature_secret):
                summary.bad_signatures += 1

        if event.get("event", "model_call") == "model_call":
            summary.model_calls += 1
            for field in TOKEN_FIELDS:
                summary.actual_tokens += int(event.get(field, 0) or 0)
            summary.billable_tokens += int(event.get("billable_tokens", 0) or 0)
            summary.cost_usd += float(event.get("cost_usd", 0.0) or 0.0)
            if event.get("model"):
                models.add(str(event["model"]))

    summary.models_used = sorted(models)
    return summary

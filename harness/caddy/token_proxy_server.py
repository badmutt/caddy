from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
import argparse
import json
import os
import time
import urllib.error
import urllib.request

from .token_proxy import TokenLogWriter, approx_tokens


HOP_BY_HOP_HEADERS = {
    "connection",
    "content-encoding",
    "content-length",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailer",
    "transfer-encoding",
    "upgrade",
}


def _estimate_request_tokens(payload: dict[str, Any]) -> int:
    text = json.dumps({
        "messages": payload.get("messages", []),
        "tools": payload.get("tools", []),
        "system": payload.get("system", ""),
        "prompt": payload.get("prompt", ""),
    }, ensure_ascii=False)
    return approx_tokens(text)


def _estimate_response_tokens(data: bytes) -> int:
    try:
        payload = json.loads(data.decode("utf-8"))
        choices = payload.get("choices", [])
        text = json.dumps(choices, ensure_ascii=False)
        usage = payload.get("usage", {}) or {}
        return int(usage.get("completion_tokens") or usage.get("output_tokens") or approx_tokens(text))
    except Exception:  # noqa: BLE001
        return approx_tokens(data.decode("utf-8", "replace"))


def _extract_usage(payload: dict[str, Any]) -> dict[str, Any]:
    usage = payload.get("usage") or {}
    if not isinstance(usage, dict):
        return {}
    return usage


def _parse_sse_usage_and_text(body: bytes) -> tuple[dict[str, Any], str]:
    """Best-effort parser for OpenAI/Ollama-like server-sent event streams."""
    usage: dict[str, Any] = {}
    text_parts: list[str] = []
    for raw_line in body.decode("utf-8", "replace").splitlines():
        line = raw_line.strip()
        if not line.startswith("data:"):
            continue
        data = line[5:].strip()
        if not data or data == "[DONE]":
            continue
        try:
            event = json.loads(data)
        except json.JSONDecodeError:
            continue
        event_usage = _extract_usage(event)
        if event_usage:
            usage = event_usage
        # OpenAI chat format.
        for choice in event.get("choices", []) or []:
            delta = choice.get("delta") or {}
            if isinstance(delta, dict) and isinstance(delta.get("content"), str):
                text_parts.append(delta["content"])
            if isinstance(choice.get("text"), str):
                text_parts.append(choice["text"])
        # Ollama-ish formats.
        if isinstance(event.get("response"), str):
            text_parts.append(event["response"])
        message = event.get("message")
        if isinstance(message, dict) and isinstance(message.get("content"), str):
            text_parts.append(message["content"])
    return usage, "".join(text_parts)


def _usage_numbers(usage: dict[str, Any], *, input_fallback: int, output_fallback: int) -> tuple[int, int, int, str]:
    if usage:
        prompt_tokens = int(usage.get("prompt_tokens") or usage.get("input_tokens") or input_fallback)
        completion_tokens = int(usage.get("completion_tokens") or usage.get("output_tokens") or output_fallback)
        reasoning_tokens = int(
            (usage.get("completion_tokens_details") or {}).get("reasoning_tokens", 0)
            or usage.get("reasoning_tokens", 0)
            or 0
        )
        return prompt_tokens, completion_tokens, reasoning_tokens, "upstream"
    return input_fallback, output_fallback, 0, "estimate"


class ProxyHandler(BaseHTTPRequestHandler):
    upstream_url: str
    upstream_key: str | None
    log_path: Path
    token_secret: str | None
    auth_token: str | None
    require_upstream_usage: bool
    request_timeout_seconds: int

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A003 - stdlib name
        return

    def _json_error(self, status: int, message: str) -> None:
        body = json.dumps({"error": message}).encode("utf-8")
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _check_auth(self) -> bool:
        if not self.auth_token:
            return True
        expected = f"Bearer {self.auth_token}"
        if self.headers.get("authorization") == expected:
            return True
        self._json_error(401, "missing or invalid proxy authorization token")
        return False

    def _build_request(self, body: bytes) -> urllib.request.Request:
        target = self.upstream_url.rstrip("/") + self.path
        req = urllib.request.Request(target, data=body, method="POST")
        for key, value in self.headers.items():
            if key.lower() in HOP_BY_HOP_HEADERS or key.lower() == "host":
                continue
            # The proxy auth token is for the proxy, not the upstream. Replace it
            # below if an upstream key is configured.
            if key.lower() == "authorization" and self.upstream_key:
                continue
            req.add_header(key, value)
        if self.upstream_key:
            req.add_header("authorization", f"Bearer {self.upstream_key}")
        req.add_header("content-type", self.headers.get("content-type", "application/json"))
        return req

    def _send_upstream_headers(self, status: int, headers: dict[str, str], *, length: int | None = None) -> None:
        self.send_response(status)
        for key, value in headers.items():
            if key.lower() in HOP_BY_HOP_HEADERS:
                continue
            self.send_header(key, value)
        if length is not None:
            self.send_header("content-length", str(length))
        self.end_headers()

    def do_POST(self) -> None:  # noqa: N802 - stdlib API
        if not self._check_auth():
            return

        length = int(self.headers.get("content-length", "0"))
        body = self.rfile.read(length)
        try:
            payload = json.loads(body.decode("utf-8"))
        except json.JSONDecodeError:
            self._json_error(400, "invalid JSON")
            return

        # OpenAI-compatible streaming requests need stream_options.include_usage
        # to expose authoritative token usage. Add it automatically when possible.
        if payload.get("stream") is True:
            stream_options = dict(payload.get("stream_options") or {})
            stream_options.setdefault("include_usage", True)
            payload["stream_options"] = stream_options
            body = json.dumps(payload).encode("utf-8")

        input_tokens = _estimate_request_tokens(payload)
        req = self._build_request(body)
        start = time.time()
        status = 502
        response_headers: dict[str, str] = {}
        response_body = b""
        is_stream = bool(payload.get("stream"))

        try:
            with urllib.request.urlopen(req, timeout=self.request_timeout_seconds) as resp:  # noqa: S310 - configured upstream
                status = resp.status
                response_headers = dict(resp.headers.items())
                content_type = response_headers.get("Content-Type") or response_headers.get("content-type") or ""
                is_stream = is_stream or "text/event-stream" in content_type.lower()
                if is_stream:
                    self._send_upstream_headers(status, response_headers)
                    chunks: list[bytes] = []
                    while True:
                        chunk = resp.readline()
                        if not chunk:
                            break
                        chunks.append(chunk)
                        self.wfile.write(chunk)
                        self.wfile.flush()
                    response_body = b"".join(chunks)
                else:
                    response_body = resp.read()
        except urllib.error.HTTPError as exc:
            status = exc.code
            response_body = exc.read()
            response_headers = dict(exc.headers.items())
        except Exception as exc:  # noqa: BLE001
            status = 502
            response_body = json.dumps({"error": str(exc)}).encode("utf-8")
            response_headers = {"content-type": "application/json"}

        usage: dict[str, Any] = {}
        response_text = ""
        if is_stream:
            usage, response_text = _parse_sse_usage_and_text(response_body)
            output_fallback = approx_tokens(response_text or response_body.decode("utf-8", "replace"))
        else:
            try:
                parsed = json.loads(response_body.decode("utf-8"))
                usage = _extract_usage(parsed)
            except Exception:  # noqa: BLE001
                usage = {}
            output_fallback = _estimate_response_tokens(response_body)

        if self.require_upstream_usage and not usage and not is_stream:
            response_body = json.dumps({"error": "upstream response did not include usage; official runs require provider usage"}).encode("utf-8")
            response_headers = {"content-type": "application/json"}
            status = 502

        prompt_tokens, completion_tokens, reasoning_tokens, usage_source = _usage_numbers(
            usage,
            input_fallback=input_tokens,
            output_fallback=output_fallback,
        )
        TokenLogWriter(self.log_path, signature_secret=self.token_secret).model_call(
            model=str(payload.get("model", "unknown")),
            input_tokens=prompt_tokens,
            output_tokens=completion_tokens,
            reasoning_tokens=reasoning_tokens,
            billable_tokens=prompt_tokens + completion_tokens + reasoning_tokens,
            metadata={
                "path": self.path,
                "status": status,
                "duration_seconds": round(time.time() - start, 3),
                "proxy": "caddy-token-proxy-server",
                "stream": is_stream,
                "usage_source": usage_source,
                "require_upstream_usage": self.require_upstream_usage,
                "usage_required_failed": bool(self.require_upstream_usage and not usage),
            },
        )

        if not is_stream:
            self._send_upstream_headers(status, response_headers, length=len(response_body))
            self.wfile.write(response_body)


def run_server(
    host: str,
    port: int,
    upstream_url: str,
    log_path: Path,
    upstream_key: str | None,
    token_secret: str | None,
    auth_token: str | None,
    require_upstream_usage: bool,
    request_timeout_seconds: int,
) -> None:
    class Handler(ProxyHandler):
        pass

    Handler.upstream_url = upstream_url
    Handler.upstream_key = upstream_key
    Handler.log_path = log_path
    Handler.token_secret = token_secret
    Handler.auth_token = auth_token
    Handler.require_upstream_usage = require_upstream_usage
    Handler.request_timeout_seconds = request_timeout_seconds
    log_path.parent.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Caddy token proxy listening on http://{host}:{port}")
    print(f"Forwarding to {upstream_url}; logging to {log_path}")
    if require_upstream_usage:
        print("Official mode: upstream usage is required for non-streaming responses.")
    server.serve_forever()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="OpenAI-compatible token proxy for Caddy demos and controlled runs.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--upstream-url", default=os.environ.get("CADDY_UPSTREAM_URL", "https://api.openai.com"))
    parser.add_argument("--upstream-key", default=os.environ.get("CADDY_UPSTREAM_API_KEY") or os.environ.get("OPENAI_API_KEY"))
    parser.add_argument("--log", required=True, help="Path to run_log.ndjson")
    parser.add_argument("--token-secret", default=os.environ.get("CADDY_TOKEN_SECRET"))
    parser.add_argument("--auth-token", default=os.environ.get("CADDY_PROXY_AUTH_TOKEN"))
    parser.add_argument("--require-upstream-usage", action="store_true", help="Reject non-streaming responses that lack provider usage data.")
    parser.add_argument("--timeout", type=int, default=180, help="Upstream request timeout in seconds.")
    args = parser.parse_args(argv)
    run_server(
        args.host,
        args.port,
        args.upstream_url,
        Path(args.log),
        args.upstream_key,
        args.token_secret,
        args.auth_token,
        args.require_upstream_usage,
        args.timeout,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

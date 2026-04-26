# Token Accounting

Official Caddy scoring uses **ActualTokens**, not provider price.

```text
ActualTokens = input_tokens + output_tokens + reasoning_tokens + tool_result_tokens_sent_to_model
```

Each line in `submission/run_log.ndjson` should be one JSON object:

```json
{
  "event": "model_call",
  "model": "example-model",
  "input_tokens": 4200,
  "output_tokens": 700,
  "reasoning_tokens": 0,
  "tool_result_tokens_sent_to_model": 1500,
  "billable_tokens": 4900,
  "cost_usd": 0.031
}
```

The harness reports both:

- `actual_tokens`: official token-efficiency denominator.
- `billable_tokens` and `cost_usd`: useful secondary deployment metrics.

## Signed logs

For local experiments, unsigned logs are fine. For a tournament, pass `--token-secret` to the runner or set `CADDY_TOKEN_SECRET` so token log events can carry an HMAC signature.

```bash
python3 -S -m caddy run \
  --task tasks/warmup/cache_invalidation \
  --agent "python3 -S examples/agents/cache_fix_agent.py" \
  --out runs/signed-cache \
  --token-secret dev-secret
```

Signed local logs are not enough by themselves because an untrusted agent could still bypass the helper. For official runs, require model traffic through a trusted proxy or gateway.

## Demo proxy

The full edition includes a small OpenAI-compatible-ish HTTP proxy for non-streaming local demos:

```bash
export CADDY_UPSTREAM_API_KEY="$OPENAI_API_KEY"
python3 -S -m caddy.token_proxy_server \
  --log runs/proxy/run_log.ndjson \
  --port 8765 \
  --token-secret dev-secret
```

Then point an agent or SDK at `http://127.0.0.1:8765/v1` as its base URL. This helper is intentionally simple and should be hardened before use in a real public contest.

## Official usage mode

For public leaderboard runs, do not rely only on self-reported `run_log.ndjson` files. Use one of these stronger sources:

1. A benchmark-controlled model gateway that logs every request and response.
2. Provider/admin usage exports reconciled by run ID.
3. Provider-signed usage records when available.

The included proxy can be run with stricter behavior:

```bash
python3 -S -m caddy.token_proxy_server \
  --log runs/proxy/run_log.ndjson \
  --port 8765 \
  --auth-token "$CADDY_PROXY_AUTH_TOKEN" \
  --require-upstream-usage
```

For streaming requests, the proxy attempts to add `stream_options.include_usage=true` and parse final usage events. If no upstream usage is available, the log marks `usage_source="estimate"`; do not accept those records for official Cloud Metered results.

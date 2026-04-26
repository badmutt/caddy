# Agent Adapters

The harness treats every agent as a command that accepts exactly one argument: a task packet JSON file.

```bash
python3 -S -m caddy run \
  --task tasks/warmup/cache_invalidation \
  --agent "python3 -S examples/agents/cache_fix_agent.py" \
  --out runs/cache-fix
```

## Minimal adapter contract

Input:

```bash
AGENT_COMMAND /path/to/task_packet.json
```

Expected behavior:

1. Read the task packet.
2. Edit files inside `repo_dir`.
3. Write token usage events to `output_dir/run_log.ndjson`.
4. Optionally write `output_dir/summary.md`.
5. Exit after one attempt.

The harness creates `patch.diff` if the agent does not.

## Task packet fields

Important fields:

```json
{
  "task_id": "public-json-merge-patch",
  "repo_dir": "/run/work/repo",
  "instructions": "Full issue text",
  "instructions_file": "/run/work/ISSUE.md",
  "token_soft_budget": 55000,
  "deadline_seconds": 300,
  "output_dir": "/run/submission",
  "public_commands": ["python3 -S -m unittest discover -s tests -p 'test_*.py'"]
}
```

`instructions_file` is a safe copy in the run workspace. It is not the original task directory.

## Token log helper

```python
from caddy.token_proxy import TokenLogWriter

log = TokenLogWriter("submission/run_log.ndjson")
log.model_call(
    model="my-agent-model",
    input_tokens=1000,
    output_tokens=300,
    tool_result_tokens_sent_to_model=500,
)
```

With signed local logs:

```python
log = TokenLogWriter("submission/run_log.ndjson", signature_secret="dev-secret")
```

For official runs, prefer the trusted proxy described in `TOKEN_ACCOUNTING.md`.

## OpenClaw adapter

`examples/agents/openclaw_adapter.sh` is a template because OpenClaw installations and CLI entrypoints may differ. The adapter should:

1. Read `repo_dir` and issue text from the task packet.
2. Point OpenClaw at `repo_dir`.
3. Route model calls through the official token proxy.
4. Write or preserve `output_dir/run_log.ndjson`.
5. Exit after a single attempt.

For the OpenClaw division, publish the OpenClaw version, model routing config, enabled tools, workspace permissions, and token proxy policy.

### Environment-driven OpenClaw adapter

`examples/agents/openclaw_env_adapter.sh` is a more concrete wrapper for custom OpenClaw-style setups. Set `OPENCLAW_COMMAND` to the command that runs your local agent loop:

```bash
export OPENCLAW_COMMAND='openclaw run --workspace "$CADDY_REPO_DIR" --instruction-file "$CADDY_INSTRUCTIONS_FILE" --token-log "$CADDY_TOKEN_LOG"'
python3 -S -m caddy run \
  --task tasks/warmup/cache_invalidation \
  --agent "examples/agents/openclaw_env_adapter.sh" \
  --out runs/openclaw-env
```

The adapter exports:

```text
CADDY_TASK_PACKET
CADDY_REPO_DIR
CADDY_OUTPUT_DIR
CADDY_INSTRUCTIONS_FILE
CADDY_OPENCLAW_PROMPT
CADDY_TOKEN_LOG
```

For a multi-agent OpenClaw/Sophia/Maia setup, route every model call through the token proxy and keep non-model orchestration logs out of `run_log.ndjson`.

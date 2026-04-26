#!/usr/bin/env bash
set -euo pipefail

TASK_PACKET="${1:?usage: openclaw_env_adapter.sh task_packet.json}"

# Configure this with the command that runs your OpenClaw/Sophia/Maia setup.
# The command receives useful environment variables below and should exit after
# one benchmark attempt.
: "${OPENCLAW_COMMAND:?Set OPENCLAW_COMMAND to your OpenClaw run command}"

readarray -t EXPORTS < <(python3 - "$TASK_PACKET" <<'PY'
import json
import pathlib
import shlex
import sys

packet_path = pathlib.Path(sys.argv[1]).resolve()
packet = json.loads(packet_path.read_text())
out = pathlib.Path(packet["output_dir"])
out.mkdir(parents=True, exist_ok=True)
prompt_file = out / "openclaw_prompt.md"
prompt_file.write_text(packet["instructions"], encoding="utf-8")

values = {
    "CADDY_TASK_PACKET": str(packet_path),
    "CADDY_REPO_DIR": packet["repo_dir"],
    "CADDY_OUTPUT_DIR": packet["output_dir"],
    "CADDY_INSTRUCTIONS_FILE": packet["instructions_file"],
    "CADDY_OPENCLAW_PROMPT": str(prompt_file),
    "CADDY_TOKEN_LOG": str(out / "run_log.ndjson"),
}
for key, value in values.items():
    print(f"export {key}={shlex.quote(value)}")
PY
)

for line in "${EXPORTS[@]}"; do
  eval "$line"
done

# Recommended: point your SDK/agent at the benchmark proxy, for example:
# export OPENAI_BASE_URL="${CADDY_PROXY_BASE_URL:-http://127.0.0.1:8765/v1}"
# export OPENAI_API_KEY="${CADDY_PROXY_AUTH_TOKEN:-unused}"

bash -lc "$OPENCLAW_COMMAND"

mkdir -p "$CADDY_OUTPUT_DIR"
[[ -f "$CADDY_OUTPUT_DIR/run_log.ndjson" ]] || : > "$CADDY_OUTPUT_DIR/run_log.ndjson"
if [[ ! -f "$CADDY_OUTPUT_DIR/summary.md" ]]; then
  cat > "$CADDY_OUTPUT_DIR/summary.md" <<'MD'
OpenClaw environment adapter completed. Configure the underlying OpenClaw command to write a more detailed summary.
MD
fi

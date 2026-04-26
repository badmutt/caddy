#!/usr/bin/env bash
set -euo pipefail

TASK_PACKET="$1"

# This is a template. Replace the command below with the CLI entrypoint for
# your OpenClaw installation/config.
#
# The adapter must:
#   1. Read repo_dir and instructions from TASK_PACKET.
#   2. Point OpenClaw at repo_dir.
#   3. Make sure all model calls are logged to output_dir/run_log.ndjson.
#   4. Exit after a single attempt.

python - "$TASK_PACKET" <<'PY_ADAPTER'
import json
import pathlib
import sys

packet = json.loads(pathlib.Path(sys.argv[1]).read_text())
print("OpenClaw adapter template")
print("repo_dir:", packet["repo_dir"])
print("output_dir:", packet["output_dir"])
print("instructions preview:", packet["instructions"][:500].replace("\n", " "))

out = pathlib.Path(packet["output_dir"])
out.mkdir(parents=True, exist_ok=True)
(out / "summary.md").write_text(
    "OpenClaw adapter template did not run an agent. Replace examples/agents/openclaw_adapter.sh with your command.\n"
)
(out / "run_log.ndjson").write_text("")
PY_ADAPTER

# Example shape only; uncomment and edit for your environment:
# openclaw run \
#   --workspace "$(jq -r .repo_dir "$TASK_PACKET")" \
#   --instruction-file "$(jq -r .instructions_file "$TASK_PACKET")" \
#   --token-log "$(jq -r .output_dir "$TASK_PACKET")/run_log.ndjson"

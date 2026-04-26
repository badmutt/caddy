#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONPATH="$ROOT/harness"
cd "$ROOT"

python3 -S -m caddy list --tasks-dir tasks
python3 -S -m caddy run \
  --task tasks/warmup/cache_invalidation \
  --agent "python3 -S examples/agents/cache_fix_agent.py" \
  --out runs/cache-fix

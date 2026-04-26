#!/usr/bin/env bash
set -euo pipefail
export PYTHONPATH="${PYTHONPATH:-$PWD/harness}"
python3 -S -m caddy run --task tasks/warmup/cache_invalidation --agent "python3 -S examples/agents/cache_fix_agent.py" --out runs/cache-fix
python3 -S -m caddy run --task tasks/warmup/slugify_feature --agent "python3 -S examples/agents/slug_fix_agent.py" --out runs/slug-fix
python3 -S -m caddy run --task tasks/public/json_merge_patch --agent "python3 -S examples/agents/json_merge_fix_agent.py" --out runs/json-merge-fix
python3 -S -m caddy run --task tasks/public/csv_numeric_summary --agent "python3 -S examples/agents/csv_stats_fix_agent.py" --out runs/csv-stats-fix
python3 -S -m caddy run --task tasks/public/url_normalizer --agent "python3 -S examples/agents/url_norm_fix_agent.py" --out runs/url-norm-fix
if command -v node >/dev/null 2>&1; then
  python3 -S -m caddy run --task tasks/language_examples/javascript/query_params --agent "python3 -S examples/agents/js_query_fix_agent.py" --out runs/js-query-fix
fi
python3 -S -m caddy leaderboard runs/*/result.json --out leaderboard/local.json --html leaderboard/local.html --csv leaderboard/local.csv --tasks-dir tasks

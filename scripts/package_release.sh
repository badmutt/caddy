#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-caddy-token-golf-full.zip}"
cd "$ROOT/.."
rm -f "$OUT"
zip -qr "$OUT" caddy -x 'caddy/runs/*' 'caddy/leaderboard/local.*' 'caddy/.pytest_cache/*' 'caddy/**/__pycache__/*' 'caddy/.git/*'
echo "$PWD/$OUT"

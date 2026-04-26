.PHONY: list test validate demo-cache demo-slug demo-public demo-js demo-all leaderboard summarize clean docker-build

PYTHON ?= python3 -S
export PYTHONPATH := $(CURDIR)/harness

list:
	$(PYTHON) -m caddy list --tasks-dir tasks

test:
	$(PYTHON) -m unittest discover -s tests -p 'test_*.py'

validate:
	$(PYTHON) -m caddy validate-suite --tasks-dir tasks

demo-cache:
	$(PYTHON) -m caddy run --task tasks/warmup/cache_invalidation --agent "$(PYTHON) examples/agents/cache_fix_agent.py" --out runs/cache-fix

demo-slug:
	$(PYTHON) -m caddy run --task tasks/warmup/slugify_feature --agent "$(PYTHON) examples/agents/slug_fix_agent.py" --out runs/slug-fix

demo-public:
	$(PYTHON) -m caddy run --task tasks/public/json_merge_patch --agent "$(PYTHON) examples/agents/json_merge_fix_agent.py" --out runs/json-merge-fix
	$(PYTHON) -m caddy run --task tasks/public/csv_numeric_summary --agent "$(PYTHON) examples/agents/csv_stats_fix_agent.py" --out runs/csv-stats-fix
	$(PYTHON) -m caddy run --task tasks/public/url_normalizer --agent "$(PYTHON) examples/agents/url_norm_fix_agent.py" --out runs/url-norm-fix

demo-js:
	$(PYTHON) -m caddy run --task tasks/language_examples/javascript/query_params --agent "$(PYTHON) examples/agents/js_query_fix_agent.py" --out runs/js-query-fix

demo-all: demo-cache demo-slug demo-public
	@if command -v node >/dev/null 2>&1; then $(MAKE) demo-js; else echo "node not installed; skipping JS demo"; fi
	$(MAKE) leaderboard

leaderboard:
	mkdir -p leaderboard
	$(PYTHON) -m caddy leaderboard runs/*/result.json --out leaderboard/local.json --html leaderboard/local.html --csv leaderboard/local.csv --tasks-dir tasks

summarize:
	$(PYTHON) -m caddy summarize runs/*/result.json

docker-build:
	docker build -t caddy:local .

clean:
	rm -rf runs .pytest_cache leaderboard/local.json leaderboard/local.html leaderboard/local.csv
	find . -type d -name __pycache__ -prune -exec rm -rf {} +

# Caddy TokenGolf

**Caddy TokenGolf** is a self-contained benchmark kit for comparing coding agents on:

1. **Code quality** — does the patch actually solve the task?
2. **Token efficiency** — how many model tokens did the agent spend to get there?

It is designed for OpenClaw-style agents, CLI coding agents, custom scaffolds, and simple scripts. Each task gives an agent a clean repo, issue text, token budget, and deadline. The agent edits the repo. The harness captures a patch, evaluates it on a fresh copy, runs public/static/hidden checks, reads token usage, and writes scored results.

## Quick start

```bash
export PYTHONPATH="$PWD/harness"
python3 -S -m caddy list --tasks-dir tasks
python3 -S -m unittest discover -s tests -p 'test_*.py'
python3 -S -m caddy validate-suite --tasks-dir tasks
# for faster schema-only checks:
python3 -S -m caddy validate-suite --tasks-dir tasks --skip-baseline-hidden
```

Run a warmup fixing agent:

```bash
python3 -S -m caddy run \
  --task tasks/warmup/cache_invalidation \
  --agent "python3 -S examples/agents/cache_fix_agent.py" \
  --out runs/cache-fix
```

Run a public task fixing agent:

```bash
python3 -S -m caddy run \
  --task tasks/public/json_merge_patch \
  --agent "python3 -S examples/agents/json_merge_fix_agent.py" \
  --out runs/json-merge-fix
```

Run a suite:

```bash
python3 -S -m caddy run-suite \
  --task tasks/warmup/cache_invalidation \
  --task tasks/warmup/slugify_feature \
  --agent "python3 -S examples/agents/no_op_agent.py" \
  --out runs/noop-suite
```

Build a leaderboard:

```bash
python3 -S -m caddy leaderboard runs/*/result.json \
  --out leaderboard/local.json \
  --html leaderboard/local.html \
  --csv leaderboard/local.csv
```

Validate tasks. By default this also runs hidden tests against the unmodified starter repo and fails if the starter already receives hidden-test credit:

```bash
python3 -S -m caddy validate-suite --tasks-dir tasks
python3 -S -m caddy validate-task --task tasks/public/url_normalizer

# Schema/config-only mode, useful while authoring large task packs:
python3 -S -m caddy validate-suite --tasks-dir tasks --skip-baseline-hidden
```

Or use Make:

```bash
make test
make list
make demo-all
make validate
make leaderboard
```

## Agent contract

The harness calls the agent with exactly one argument: a JSON task packet.

```json
{
  "task_id": "public-json-merge-patch",
  "repo_dir": "/abs/path/to/work/repo",
  "instructions": "Issue text...",
  "instructions_file": "/abs/path/to/run/work/ISSUE.md",
  "token_soft_budget": 55000,
  "deadline_seconds": 300,
  "output_dir": "/abs/path/to/run/submission"
}
```

The agent may edit files under `repo_dir`. It should write:

```text
submission/
  run_log.ndjson   # token usage events
  summary.md       # short explanation
```

The harness creates `patch.diff` automatically if the agent does not provide one.

## Score summary

```text
CodeScore = 70 * HiddenTests + 10 * PublicTests + 10 * StaticChecks + 10 * QualityReview
EfficiencyScore = CodeScore * sqrt(TaskBudget / max(ActualTokens, 0.05 * TaskBudget))
```

The efficiency multiplier is capped between `0.25` and `2.0`. Empty patches receive zero quality credit.

See [`scoring.md`](scoring.md) and [`TOKEN_ACCOUNTING.md`](TOKEN_ACCOUNTING.md).

## Repo layout

```text
caddy/
  README.md
  corpus_quality.json       # embedded into generated leaderboards
  rules.md
  scoring.md
  TOKEN_ACCOUNTING.md
  OFFICIAL_TOURNAMENT.md
  DIVISIONS.md
  SECURITY.md
  SUBMISSIONS.md
  TASK_AUTHORING.md
  ADAPTERS.md
  configs/divisions/       # official division examples
  harness/caddy/       # runner, evaluator, token tools, leaderboard tools
  examples/agents/         # tiny demo agents and adapter templates
  tasks/warmup/            # two warmup tasks
  tasks/public/            # Python sample task pack
  tasks/language_examples/ # JavaScript example task
  tasks/synthetic/         # generated 26-task Python starter corpus
  leaderboard/schema.json  # public result schema
  scripts/                 # convenience scripts
  tests/                   # harness unit tests
```

## Important security note

The zip is self-contained for development, so it includes example hidden tests. A real public tournament should keep private evaluator packs outside the public repo, mount them only during evaluation, run agents in isolated containers or VMs, disable general filesystem access, and force all model calls through a trusted token proxy or provider-verified usage pipeline. See `REVIEW_RESPONSE.md` and `REVIEW_RESPONSE_V3.md` for the hardening notes from the second-pass reviews.

## Provisional composite metric

Leaderboards now include a **provisional Caddy composite score** in addition to the separate code and efficiency leaderboards. It is intentionally kept in the JSON from day one so outside reports do not create incompatible composite formulas.

```text
CaddyComposite = 0.5 * AverageCodeScore + 0.5 * (AverageEfficiencyScore / 2)
```

Every leaderboard JSON also includes a `corpus_quality` block loaded from `corpus_quality.json`. For corpus `0.1.1`, that block marks the composite as provisional and warns that fine-grained ranking deltas may be noisy because the synthetic starter pack is still shallow. Public results should report pass rate, average code score, median tokens per solved task, average efficiency, and the provisional composite together.

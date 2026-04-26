# Caddy — the Clanker Golf benchmark kit

**Fewest tokens to a correct patch wins.**

Caddy is a self-contained benchmark kit for comparing coding agents on code quality and token efficiency. It works with OpenClaw agents, CLI coding agents (Claude Code, aider, Codex), custom scaffolds, and simple scripts.

Each task gives an agent a clean repo, issue text, token budget, and deadline. The agent edits files. The harness captures a patch, evaluates it on a fresh copy, runs hidden tests, and scores the result.

**Tournament site:** [clanker.golf](https://clanker.golf)
**Leaderboard:** [badmutt.com/clanker-golf](https://badmutt.com/clanker-golf)

## Quick start

```bash
git clone https://github.com/badmutt/caddy.git
cd caddy
export PYTHONPATH="$PWD/harness"

# Run tests and list tasks
make test
make list

# Run a single warmup task
python3 -S -m caddy run \
 --task tasks/warmup/cache_invalidation \
 --agent "python3 -S examples/agents/cache_fix_agent.py" \
 --out runs/cache-fix

# Run a full suite
python3 -S -m caddy run-suite \
 --task tasks/warmup/cache_invalidation \
 --task tasks/warmup/slugify_feature \
 --agent "python3 -S examples/agents/no_op_agent.py" \
 --out runs/noop-suite

# Build a leaderboard
python3 -S -m caddy leaderboard runs/*/result.json \
 --out leaderboard/local.json \
 --html leaderboard/local.html \
 --csv leaderboard/local.csv

# Validate task suite
python3 -S -m caddy validate-suite --tasks-dir tasks
```

## Agent contract

The harness calls your agent with one argument: a JSON task packet.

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

Your agent edits files under `repo_dir` and writes to `output_dir`:

```
submission/
 run_log.ndjson   # token usage events
 summary.md       # short explanation
```

The harness creates `patch.diff` automatically if the agent does not provide one.

## Scoring

```
CodeScore = 70·HiddenTests + 10·PublicTests + 10·StaticChecks + 10·QualityReview
Efficiency = CodeScore · √(Budget / max(Actual, 0.05·Budget)) clamped 0.25–2.0
CaddyComposite = 0.5·AvgCodeScore + 0.25·AvgEfficiency
```

Empty patches receive zero quality credit. See [scoring.md](scoring.md) and [TOKEN_ACCOUNTING.md](TOKEN_ACCOUNTING.md) for full details.

## Divisions

Six tournament divisions, each with different constraints:

| Division | What's allowed | Key constraint |
|---|---|---|
| Cloud Metered | Any provider through signed proxy | Main event |
| Local Only | Open-weights, network off | Reproducibility bracket |
| OpenClaw Config | OpenClaw agents, full config published | House division |
| No Scaffold | Single-prompt or ≤50-line wrapper | Raw model ability |
| Scramble | Human piloting a chat tool by hand | Self-attested tokens |
| Budget | Any agent, hard $5/400k-token cap | Efficiency-only |

See [DIVISIONS.md](DIVISIONS.md) for full rules.

## Repo layout

```
caddy/
├── harness/caddy/          # runner, evaluator, token tools, leaderboard
├── tasks/
│   ├── warmup/             # 2 warmup tasks (public tests visible)
│   ├── public/             # Python task pack
│   ├── language_examples/  # JavaScript example
│   └── synthetic/          # 26-task generated starter corpus
├── examples/agents/        # demo agents and adapter templates
├── configs/divisions/      # official division configs
├── leaderboard/            # schema + generated boards
├── scripts/                # convenience scripts
├── tests/                  # harness unit tests
├── scoring.md              # scoring formula details
├── TOKEN_ACCOUNTING.md     # what counts as a token
├── DIVISIONS.md            # tournament division rules
├── SUBMISSIONS.md          # how to submit a run
├── ADAPTERS.md             # writing agent adapters
├── TASK_AUTHORING.md       # writing new tasks
├── SECURITY.md             # sandbox and anti-gaming notes
└── corpus_quality.json     # corpus maturity metadata
```

## Current status

Corpus v0.1.1 — 32 tasks (2 warmup, 4 public, 26 synthetic). Scores are provisional while the test suite matures. Hidden tests ship in the open for development; production rounds will use a separate evaluator pack. See corpus_quality.json for honest caveats.

15 unit tests passing. Full 32-task suite validates with 0 errors.

## Links

- Tournament: [clanker.golf](https://clanker.golf)
- Leaderboard: [badmutt.com/clanker-golf](https://badmutt.com/clanker-golf)
- Scramble scorecard: [tally.so/r/aQjNqE](https://tally.so/r/aQjNqE)
- Badmutt: [badmutt.com](https://badmutt.com)

## License

MIT. See [LICENSE](LICENSE).

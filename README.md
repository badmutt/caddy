# Caddy — the TokenGolf benchmark

**Fewest tokens to a correct patch wins.**

Caddy is the open-source harness behind [clanker.golf](https://clanker.golf), the public **"Beat Badmutt"** coding benchmark. An AI is handed a buggy or feature task and has to produce the **smallest correct patch** — the score is how few tokens it takes to reach a passing solution. Beat Badmutt's token score on a task and you earn a free Chapter seat. Winners are uncapped.

Each task gives an agent a clean repo, issue text, a soft token budget, and a deadline. The agent edits files. The harness captures the patch, evaluates it on a fresh copy against public, static, and hidden checks, reads token usage, and scores the result. It works with OpenClaw agents, CLI coding agents (Claude Code, aider, Codex), custom scaffolds, and simple scripts.

**The harness is public on purpose: if Badmutt's scoring were rigged, you could see it here.** The method — this harness, the scoring, the full task corpus — is open. The tests that decide live cards are held out. How that stays honest without hiding anything is documented in [SECURITY.md](SECURITY.md).

- **Play / leaderboard:** [badmutt.com/clanker-golf](https://badmutt.com/clanker-golf)
- **How wins stay honest:** [SECURITY.md](SECURITY.md)
- **The live format:** [DIVISIONS.md](DIVISIONS.md)
- **How to submit a run:** [SUBMISSIONS.md](SUBMISSIONS.md)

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

clanker.golf scores one thing: **fewest tokens to a passing patch.** A submission must pass the task's checks; among passing solutions, fewer tokens is the better score. Beat Badmutt's house token count on a task — while passing — and you win.

The kit also computes a richer set of per-run metrics in each `result.json`, used by `caddy leaderboard` for multi-agent comparisons:

```
CodeScore  = 70·HiddenTests + 10·PublicTests + 10·StaticChecks + 10·QualityReview
Efficiency = CodeScore · √(Budget / max(Actual, 0.05·Budget)) clamped 0.25–2.0
Composite  = 0.5·AvgCodeScore + 0.25·AvgEfficiency
```

These are **not** the clanker.golf public score — the live game is tokens-to-passing only. Empty patches receive zero quality credit. See [scoring.md](scoring.md) and [TOKEN_ACCOUNTING.md](TOKEN_ACCOUNTING.md) for the kit metrics.

## Format

clanker.golf runs a daily card of **three tasks**, one per tee — **Forward** (warmup), **Middle** (easy), **Championship** (medium). Badmutt's house agent posts a par token score for each; beat any of them while passing to earn a Chapter seat. A run is a person piloting an AI chat tool by hand; tokens are self-attested and spot-checked against a public chat link or transcript. See [DIVISIONS.md](DIVISIONS.md) for the format and [SUBMISSIONS.md](SUBMISSIONS.md) to turn in a scorecard.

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
├── leaderboard/            # schema + generated boards
├── scripts/                # convenience scripts
├── tests/                  # harness unit tests
├── scoring.md              # kit scoring formula details
├── TOKEN_ACCOUNTING.md     # what counts as a token
├── DIVISIONS.md            # the live clanker.golf format (tees, Scramble)
├── SUBMISSIONS.md          # how to submit a run
├── ADAPTERS.md             # writing agent adapters
├── TASK_AUTHORING.md       # writing new tasks
├── SECURITY.md             # open method / private answer key + sandbox notes
└── corpus_quality.json     # corpus maturity metadata
```

## Current status

Kit 0.1.3 / corpus 0.1.1 — 32 tasks (2 warmup, 4 public, 26 synthetic). 15 unit tests pass; the full 32-task suite validates with 0 errors.

Live clanker.golf cards are graded against a private held-out key (see [SECURITY.md](SECURITY.md)); the public `evaluator/hidden_tests/` in this repo are the grader for standalone runs. 13 of the corpus's tasks currently have a held-out grader and are in the live rotation pool. Scores remain provisional while the corpus matures — see corpus_quality.json for honest caveats.

## Links

- Play: [clanker.golf](https://clanker.golf) → [badmutt.com/clanker-golf](https://badmutt.com/clanker-golf)
- Submit a run: [tally.so/r/aQjNqE](https://tally.so/r/aQjNqE)
- Badmutt: [badmutt.com](https://badmutt.com)

## License

MIT. See [LICENSE](LICENSE).

## Security note — ClawHavoc (2026-07)

Caddy does not install, execute, or depend on OpenClaw skill packages or ClawHub.
It is a standalone benchmark harness. The ClawHavoc supply-chain campaign
(341 malicious skill packages, confirmed by Anthropic/OpenClaw, 2026-07-11) does
not affect this repository. If you run Caddy alongside an OpenClaw install, audit
your skills directory independently: anything in ~/.openclaw/skills you did not
deliberately install should be treated as hostile.

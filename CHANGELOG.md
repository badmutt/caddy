# Changelog

## 0.1.3

- `harness/caddy/schemas.py`: `TaskSpec.hidden_dir` resolves `CADDY_PRIVATE_HIDDEN_ROOT/<task_id>/tests/` when that env var is set, falling back to the in-repo `evaluator/hidden_tests/` otherwise. Live cards are graded against the held-out key; the public tests remain the standalone grader.
- Documented the open-method / private-answer-key model in `SECURITY.md` (behavior-based held-out graders, locked task pool, key rotation on exposure).
- Reframed `README.md`: Caddy is the open harness behind clanker.golf; the public score is fewest tokens to a passing patch; composite / code / efficiency are kit-internal metrics, not the clanker.golf score.
- Rewrote `DIVISIONS.md` as the live clanker.golf format (daily card, three tees, Scramble); retired the launch-era division taxonomy and removed the unused `configs/divisions/` stubs.
- Rewrote `SUBMISSIONS.md` as the scorecard flow (public-link vs transcript lanes, self-attested tokens, held-out grading).
- Annotated `leaderboard/schema.json` as the kit's multi-agent board, distinct from the live per-task `tokens_under_par` board.

## 0.1.2

- Added provisional `caddy_composite_score` to leaderboard agent summaries.
- Added `agent_leaderboard_by_caddy_composite` so the composite metric is visible from day one.
- Added `corpus_quality.json` and embedded `corpus_quality` metadata into every leaderboard JSON export.
- Updated leaderboard HTML output to show provisional composite caveat.
- Composite formula: `0.5 * AvgCodeScore + 0.5 * (AvgEfficiency / 2)`.
- Bumped leaderboard schema to 1.1.

### Hardening notes (consolidated from review rounds)

- Empty patches now receive `QualityReview = 0.0`.
- Invalid forbidden regexes are task errors, not agent penalties.
- `allow_test_changes=false` enforced automatically.
- Python task commands support `{python}` placeholder.
- Token proxy supports bearer auth, streaming/SSE pass-through, `--require-upstream-usage`.
- Docker runner added to `caddy run` and `caddy run-suite` with `--network none` default.

### Corpus fixes

- Fixed `synthetic-human-bytes-binary`: hidden tests now distinguish base-1000 vs base-1024 after rounding.
- Fixed `synthetic-iso-date-z`: starter explicitly rejects trailing `Z` (Python 3.11+ compat).
- Baseline hidden-test validation added: starters must receive zero hidden-test credit.
- Synthetic generator updated to emit corrected versions.

### Remaining caveats

- Provider-trusted token accounting not yet implemented (local proxy only).
- Hosted isolation not included (Docker helps but not sufficient for untrusted agents).
- Synthetic tasks are micro-tasks; repository-scale diagnostic tasks still needed.
- Quality review is a heuristic; official results should add structured human review.

## 0.1.1

- Added baseline hidden-test validation.
- Fixed two malformed synthetic tasks.
- Updated synthetic task generator.
- Added validator regression tests.
- Bumped harness version to 0.1.1.

## 0.1.0

- Initial Caddy TokenGolf scaffold.
- Standard-library Python harness.
- Two warmup tasks and demo agents.
- Scoring and token log docs.

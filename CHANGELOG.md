# Changelog

## 0.1.1

- Added baseline hidden-test validation: starter repos must receive zero hidden-test credit before any patch.
- Fixed two malformed synthetic tasks: `synthetic-human-bytes-binary` and `synthetic-iso-date-z`.
- Updated the synthetic task generator so regenerated packs keep those fixes.
- Added validator regression tests for baseline-hidden pass detection.
- Bumped harness version to 0.1.1.

## 0.1.0

- Initial Caddy TokenGolf scaffold.
- Standard-library Python harness.
- Two warmup tasks.
- Demo agents.
- Scoring and token log docs.

## 0.1.2

- Added a provisional `caddy_composite_score` to leaderboard agent summaries.
- Added `agent_leaderboard_by_caddy_composite` so the composite metric remains visible from the first public result.
- Added `corpus_quality.json` and embedded `corpus_quality` metadata into every leaderboard JSON export.
- Updated the leaderboard HTML output to show the provisional composite caveat.
- Bumped the leaderboard schema to `1.1`.

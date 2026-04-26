# Review response v4 — keep the composite, but label it honestly

The final review made one process point: do not hide the Caddy composite score just because the v0.1.1 corpus is not mature enough for fine-grained ranking claims.

That is correct. If the official kit omits a composite, downstream reports are likely to invent their own formulas. This version keeps a composite metric in the code path from day one and labels it provisional.

## Code changes

- `leaderboard.py` now emits `agent_leaderboard_by_caddy_composite`.
- Each agent summary now includes `caddy_composite_score`, `caddy_composite_status`, and `caddy_composite_components`.
- Leaderboard JSON now includes `caddy_composite_definition`.
- Leaderboard JSON now includes a `corpus_quality` block.
- `corpus_quality.json` records the v0.1.1 caveat: the starter corpus has 32 tasks, 26 synthetic micro-tasks, and single-assertion hidden-test coverage concerns.
- The HTML leaderboard shows the composite formula and corpus caveat near the top of the page.

## Formula

```text
CaddyComposite = 0.5 * AverageCodeScore + 0.5 * (AverageEfficiencyScore / 2)
```

The `/ 2` maps the capped efficiency score, whose maximum is 200 under the default formula, back onto the same rough 0..100 scale as Code Score.

## Reporting guidance

For corpus `0.1.1`, publish the composite, but never alone. A first public result should include:

- hidden pass rate across all 32 tasks;
- average code score on the 6 hand-crafted tasks separately;
- median tokens per solved task across the full corpus;
- average efficiency score with the code-score floor caveat;
- provisional Caddy composite score.

The composite should become non-provisional only after the task corpus has deeper hidden-test coverage and more repository-scale diagnostic tasks.

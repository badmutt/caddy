# Scoring

Each task produces two main scores: `code_score` and `efficiency_score`.

## Code Score

```text
CodeScore = 70 * HiddenTests + 10 * PublicTests + 10 * StaticChecks + 10 * QualityReview
```

Each component is normalized to `0.0` through `1.0`.

| Component | Weight | Meaning |
|---|---:|---|
| HiddenTests | 70 | Private tests that check true task behavior. |
| PublicTests | 10 | Tests visible in the repo. |
| StaticChecks | 10 | Compile, lint, typecheck, security, or formatting checks. |
| QualityReview | 10 | Automatic quality heuristic in the MVP; can be replaced with human review. |

A submission can be disqualified from the task and receive `0` if it changes forbidden files, tampers with evaluators, or uses a forbidden strategy.

## Automatic quality heuristic

The starter harness computes `QualityReview` from:

```text
35% patch size
30% changed-file focus
25% obvious hack-pattern avoidance
10% dependency restraint
```

Task authors can tune `max_patch_lines`, `max_changed_files`, and `forbidden_patterns` in `task.json`.

## Token Efficiency Score

```text
EfficiencyScore = CodeScore * sqrt(TaskBudget / max(ActualTokens, 0.05 * TaskBudget))
```

The multiplier is capped:

```text
minimum multiplier = 0.25
maximum multiplier = 2.0
```

This rewards concise successful agents without letting trivial zero-token or near-zero-token runs dominate.

## Leaderboard qualification

Recommended:

```text
Efficiency leaderboard requires average CodeScore >= 60.
```

This prevents a failing low-token agent from appearing efficient.

## Token accounting

Count all model-related tokens:

```text
ActualTokens = input_tokens + output_tokens + reasoning_tokens + tool_result_tokens_sent_to_model
```

The official token log is `run_log.ndjson`. Each line should be a JSON object like:

```json
{
  "event": "model_call",
  "model": "example-model",
  "input_tokens": 4200,
  "output_tokens": 700,
  "reasoning_tokens": 0,
  "tool_result_tokens_sent_to_model": 1500,
  "cost_usd": 0.031
}
```

The harness also reports `billable_tokens` and `cost_usd` when provided, but the default ranking uses `actual_tokens`.

## Empty patch behavior

An empty patch receives `QualityReview = 0.0`. It may still earn public/static points if the unmodified repository already passes those checks, but it receives no quality credit for simply doing nothing. This keeps low-token no-op submissions from accumulating artificial quality points.

## Forbidden-pattern validation

`forbidden_patterns` are regular expressions. Invalid regexes are task-authoring errors caught by `validate-task`; they are not treated as agent failures during scoring.

## Provisional Caddy composite score

The primary public metrics remain:

```text
PassRate
AverageCodeScore
MedianTokensPerSolvedTask
AverageEfficiencyScore
```

The leaderboard also reports a provisional single-number Caddy composite so that early reports use one consistent reference instead of inventing incompatible formulas.

```text
CaddyComposite = 0.5 * AverageCodeScore + 0.5 * (AverageEfficiencyScore / 2)
```

`AverageEfficiencyScore / 2` maps the capped efficiency range back onto a rough `0..100` scale before averaging it with Code Score.

For corpus `0.1.1`, this composite is explicitly provisional. The starter corpus has 32 tasks, including 26 narrow synthetic micro-tasks, and the included `corpus_quality.json` flags the single-assertion hidden-test concern. Fine-grained composite-score deltas should be interpreted cautiously until the corpus has deeper hidden-test coverage and more repo-scale diagnostic tasks.

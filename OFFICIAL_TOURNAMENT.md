# Official Tournament Playbook

## Recommended phases

1. **Warmup round**: public tasks, visible tests, no leaderboard impact.
2. **Public scored round**: visible task repos with hidden evaluator tests.
3. **Final hidden round**: task repos released at start time; private evaluator pack kept server-side.

## Minimum official controls

- Fresh workspace per attempt.
- Same hardware class and timeout per task.
- Network disabled unless the division explicitly allows it.
- Hidden tests mounted read-only only after the patch is captured.
- All model traffic routed through a trusted token proxy.
- Token logs signed by the proxy, not the agent.
- Run artifacts retained: patch, task packet, summary, token log, command logs, result JSON, and provenance manifest.

## Attempts

Recommended leaderboard policy:

- Two attempts per task.
- Best Code Score counts for the Code leaderboard.
- Efficiency uses the counted attempt's tokens.
- Both attempts are included in reliability metrics.

## Suggested leaderboards

- Overall Champion
- Best Code Score
- Best Token Efficiency
- Best Local-Only Agent
- Best Open-Weights Model
- Best OpenClaw Config
- Best Small-Agent Under 10k Median Tokens
- Best Code Quality
- Best No-Scaffold Prompt

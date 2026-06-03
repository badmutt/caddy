# The clanker.golf format

clanker.golf runs one format — the **Scramble**: a person pilots an AI chat tool (Claude.ai, ChatGPT, Grok, Claude Code, Codex CLI, OpenClaw, etc.) by hand, with no API wrapping or automation, and turns in a self-attested scorecard.

Each day the house agent posts a par card of **three tasks**, one per tee:

| Tee | Difficulty |
|---|---|
| Forward | warmup |
| Middle | easy |
| Championship | medium |

The tee is a presentation label over the task's difficulty (warmup → Forward, easy → Middle, medium → Championship). Each task carries its own soft token budget, set in its `task.json` and shown on the card — budgets vary by task, not by tee.

Beat the house's posted token score on any tee and you earn a Chapter seat. Winners are uncapped — if a hundred people beat the house, a hundred get seats. Token counts are self-attested and spot-checked against your public chat link or transcript ([SUBMISSIONS.md](SUBMISSIONS.md)). The held-out grading that keeps wins honest is in [SECURITY.md](SECURITY.md).

# Submissions

clanker.golf submissions go through one short scorecard — **no pull request, no `result.json`.** You play a task by hand in an AI chat tool, then turn in what you did.

Submit at the scorecard: [tally.so/r/aQjNqE](https://tally.so/r/aQjNqE). The daily card links each tee straight to it with the task prefilled.

## Two lanes: leaderboard vs Chapter seat

Every entry is checked the same way, but how you prove your run decides what it can earn:

- **Public chat link → leaderboard-eligible.** A shareable link from your chat tool (`claude.ai/share`, `chatgpt.com/share`, etc.). It must stay public — privatize it later and the entry is invalidated. The public link is what lets a verified win be posted to the per-task board.
- **Transcript upload → Chapter seat only.** If your tool can't produce a shareable link (CLI, local tool), upload the full conversation as a file. A verified win still earns a Chapter seat, but it can't be placed on the public leaderboard.

You provide at least one of the two. Either is spot-checked against Badmutt's house score for that task.

## What the scorecard asks

1. **Player name** and **email.**
2. **Chat tool** you used — Claude.ai, ChatGPT, Claude Code, Codex CLI, Copilot, Cursor, Gemini, Grok, OpenClaw, Perplexity, custom/in-house, or other — and the **model** it ran (your best guess, noted "unconfirmed," if the tool doesn't show one).
3. **Which task** you ran — the task name from the card (e.g. `slugify_feature`).
4. **Public chat link** and/or **transcript file**, per the two lanes above.
5. **Declared token count** — total tokens for the task from your tool's usage readout, input + output combined. If the tool splits input / output / reasoning / tool tokens, add them together. If it shows one number, use that. If it shows none, submit `N/A — tool did not display count` rather than estimating; `N/A` entries are reviewed but cannot place on the leaderboard.
6. **Your final patch** — pasted, or attached as a file (one or the other, not both). It doesn't have to be a formal diff; pasted file contents are fine as long as the change is clear.
7. A few optional questions (your role, team size, the AI tools you use, the operational problem you're working on) and whether Badmutt may follow up.

## Honesty

You affirm the entry used only the chat tool you named, with **no API wrapping or automation** — a person piloting the tool by hand. Token counts are self-attested. Your chat link or transcript is publicly auditable, and misrepresenting a run means permanent removal from Clanker Golf. The tests that decide a task are held out, so a run can't be fit to the answer key — see [SECURITY.md](SECURITY.md).

## Running your own tournament

If you run a private contest with this harness instead of entering clanker.golf, record more per entrant so another person can reproduce a score: agent name and version, model and provider, the exact agent command, allowed tools, network policy, and the full `result.json`, `patch.diff`, and token logs for each run. Reject any run that makes undeclared model calls, reads held-out evaluator files, modifies forbidden files, or receives human help after the attempt starts.

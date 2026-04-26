# What was missing from the original MVP zip

The first zip was a runnable proof of concept, but it was not yet a complete tournament kit. The main gaps were:

1. **Task-path leak**: the task packet pointed `instructions_file` at the original task folder, which made it too easy for a local agent to discover sibling hidden evaluator files. The full edition copies `ISSUE.md` into the run workspace and points agents only at that safe copy.
2. **Suite runner**: the MVP could run one task at a time, but not a full task suite with one command.
3. **Leaderboard generation**: there was no JSON/CSV/HTML leaderboard builder.
4. **Task validation**: no checker for malformed task packs, missing commands, or risky config.
5. **Signed token logs**: token logs were readable, but there was no optional HMAC signature support.
6. **Token proxy server**: the MVP only had a local log helper, not a simple OpenAI-compatible-ish proxy for metered calls.
7. **Stronger anti-gaming checks**: forbidden path checks only looked at patch headers. The full edition also checks post-apply changed files.
8. **More tasks**: the MVP had two warmups only. This tournament-kit revision includes the public Python tasks, the JavaScript language example, and a generated 26-task synthetic Python starter corpus.
9. **More demo agents**: the MVP had two fixing agents. The full edition includes demo agents for every included sample task.
10. **Tournament docs**: no official divisions, submission rules, security notes, or token-accounting guide.
11. **Docker/sandbox support**: the MVP had a Dockerfile. This revision adds Docker execution flags to `run` and `run-suite`, with `--network none` by default.
12. **CI template**: no GitHub Actions workflow for harness tests and validation.
13. **Provenance utilities**: no file-hash manifest tools for reproducible runs.
14. **Pack docs**: no README files for task packs and language examples.

Even the full edition is still a local benchmark scaffold unless you run agents inside isolated containers or VMs and require all model traffic through a trusted proxy.

## Second-pass hardening added

- Empty patches now receive zero quality credit.
- Invalid forbidden regexes fail task validation.
- `allow_test_changes=false` is enforced by the evaluator.
- Python task commands can use `{python}`.
- The token proxy now supports auth, streaming pass-through, and stricter upstream-usage mode.
- The included task pack now validates at 32 tasks.

Remaining public-tournament blockers: hosted isolation, private evaluator mounts, and provider-trusted token usage reconciliation.

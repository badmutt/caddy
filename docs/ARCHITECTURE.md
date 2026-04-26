# Architecture

```text
agent command
   |
   v
caddy runner
   |-- copies task repo into runs/<id>/work/repo
   |-- copies ISSUE.md into runs/<id>/work/ISSUE.md
   |-- initializes a git baseline
   |-- writes task_packet.json with only safe run paths
   |-- runs the agent once
   |-- captures patch.diff from git diff
   |-- reads run_log.ndjson
   v
caddy evaluator
   |-- copies original task repo into runs/<id>/eval/repo
   |-- applies patch.diff
   |-- checks forbidden changed paths from patch and post-apply diff
   |-- runs public commands
   |-- runs static commands
   |-- runs hidden commands
   |-- computes Code Score
   |-- computes Efficiency Score
   v
runs/<id>/result.json
```

## Main modules

| Module | Purpose |
|---|---|
| `runner.py` | Creates workspaces, runs agents, captures patches. |
| `evaluate.py` | Applies patches and runs scoring commands. |
| `scoring.py` | Code and efficiency score formulas. |
| `tokens.py` | Token log reading and optional signature verification. |
| `token_proxy.py` | Local log writer helper for adapters. |
| `token_proxy_server.py` | Small HTTP proxy for demo metering. |
| `leaderboard.py` | JSON/CSV/HTML leaderboard generation. |
| `validate.py` | Task metadata checks. |
| `suite.py` | Multi-task runner. |
| `sandbox.py` | Docker command helper. |
| `provenance.py` | File hash and environment manifests. |

The local harness is intentionally inspectable. A production tournament should add an outer container/VM sandbox so agents cannot scan the host filesystem.

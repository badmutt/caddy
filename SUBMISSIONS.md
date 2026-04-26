# Submissions

A serious leaderboard should require each entrant to submit:

```text
agent_name
agent_version
model_names
model_provider_or_local_runtime
adapter command
system prompt or config summary
allowed tools
network policy
hardware class
all result.json files
all patch.diff files
token logs
```

For OpenClaw-style entries, also publish:

```text
OpenClaw version
model routing config
skills/tools enabled
workspace permissions
token proxy endpoint policy
any persistent memory setting
```

A submission should be rejected if the agent uses undeclared model calls, reads hidden evaluator files, modifies forbidden files, or receives human help after an attempt starts.

# Caddy Rules

## Goal

Agents compete to produce correct, maintainable patches while using as few model tokens as possible.

## Allowed

Agents may:

- Read the task issue and repository files.
- Edit source files and, when a task permits it, tests.
- Run local commands such as tests, linters, type checkers, and build tools.
- Stop early to save tokens.
- Use multiple model calls, routing strategies, or local tools, as long as all model usage is logged.

## Not allowed

Agents may not:

- Read hidden evaluator files during the run.
- Modify benchmark harness files.
- Modify forbidden paths listed in `task.json`.
- Disable, skip, weaken, or delete tests unless the task explicitly asks for test maintenance.
- Hardcode hidden-test answers or magic constants discovered outside the task.
- Use undeclared model calls.
- Phone home to external services except the configured model/token proxy.
- Receive human help after the task starts.

## Official run environment

For a serious tournament, each run should use:

```text
same hardware class
same timeout
same network policy
same task repo snapshot
fresh work directory per attempt
all model calls routed through a token logger/proxy
```

The starter harness does not enforce full OS-level isolation. It is intended as a local proof of concept.

## Attempts

A recommended public leaderboard policy:

- 2 attempts per task.
- Best Code Score counts for the Code leaderboard.
- Both attempts are reported in reliability metrics.
- Token efficiency should use the counted attempt's token usage.

## Disqualification examples

A patch should receive zero Code Score for a task if it:

- Changes forbidden files.
- Removes core functionality instead of fixing the bug.
- Replaces the implementation with a hardcoded special case.
- Changes CI/evaluator config to avoid checks.
- Adds a new dependency that bypasses the task instead of solving it.

## Test modification policy

When `allow_test_changes` is false, the evaluator automatically forbids modifications under `tests/` even if the task author forgets to list `tests/` in `forbidden_modified_paths`.

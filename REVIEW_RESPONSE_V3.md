# Response to Synthetic Corpus Review

A follow-up review found two real problems in the v2 synthetic corpus and one validator gap.

## Fixed in this revision

- **Baseline hidden-test validation added.** `validate-task` and `validate-suite` now run each task's hidden commands against the unmodified starter repo. If the starter receives any hidden-test credit, validation fails with an error. This catches tasks where hidden assertions are too weak, the bug is already fixed by runtime behavior, or hidden commands are misconfigured.
- **`synthetic-human-bytes-binary` fixed.** The hidden tests now include values that distinguish base-1000 from base-1024 formatting after one-decimal rounding, including `1000`, `1_000_000`, and `1_073_741_824`.
- **`synthetic-iso-date-z` fixed.** The starter implementation now explicitly rejects trailing `Z`, making the task valid on Python 3.11+ where `datetime.fromisoformat()` already accepts `Z`.
- **Synthetic generator updated.** `scripts/generate_synthetic_tasks.py` now emits the corrected versions of both affected tasks.
- **Regression tests added.** The test suite now checks that a task whose starter passes hidden tests is rejected by validation.

## Validation behavior

By default, validation performs the baseline hidden check:

```bash
python3 -S -m caddy validate-suite --tasks-dir tasks
```

For quick schema-only checks, skip it explicitly:

```bash
python3 -S -m caddy validate-suite --tasks-dir tasks --skip-baseline-hidden
```

The per-command timeout defaults to 10 seconds and can be tuned:

```bash
python3 -S -m caddy validate-suite --tasks-dir tasks --baseline-timeout-seconds 2
```

## Current local checks

This revision was checked locally with:

```text
Unit tests: 13 passed
Task validation: 32 tasks, 0 errors, 0 warnings, baseline hidden checked
No-op evaluation: 32 tasks, 0 hidden-positive tasks, all CodeScore 20.0
Demo fixing agents: 6 included demos scored CodeScore 100.0
```

## Remaining caveat

The 26 synthetic tasks are still micro-tasks. They are useful as a harness reliability probe, but public benchmark claims should distinguish them from repository-scale diagnostic tasks.

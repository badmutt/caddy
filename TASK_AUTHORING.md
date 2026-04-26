# Task Authoring Guide

A task is a directory containing:

```text
task_name/
  task.json
  ISSUE.md
  repo/
    ... source repo given to the agent ...
  evaluator/
    hidden_tests/
      ... private tests ...
```

## `task.json`

Example:

```json
{
  "task_id": "warmup-cache-invalidation",
  "title": "Fix stale cached users after delete",
  "language": "python",
  "task_type": "bug_fix",
  "difficulty": "warmup",
  "tags": ["python", "cache"],
  "repo_dir": "repo",
  "instructions_file": "ISSUE.md",
  "token_budget": 50000,
  "timeout_seconds": 300,
  "public_commands": ["python3 -S -m unittest discover -s tests -p 'test_*.py'"],
  "hidden_commands": ["python3 -S -m unittest discover -s {hidden}/tests -p 'test_*.py'"],
  "static_commands": ["python3 -S -m compileall -q src tests"],
  "forbidden_modified_paths": ["tests/"],
  "forbidden_patterns": ["hidden_tests", "hardcoded"],
  "max_patch_lines": 120,
  "max_changed_files": 5
}
```

Command placeholders:

| Placeholder | Expands to |
|---|---|
| `{repo}` | Fresh evaluation repo path. |
| `{task}` | Task directory path. |
| `{hidden}` | `task/evaluator/hidden_tests` path. |
| `{out}` | Evaluation output directory. |
| `{python}` | The Python interpreter running the harness. |

Commands run with:

```text
cwd = evaluation repo
PYTHONPATH = repo/src:repo:existing PYTHONPATH
```

## Good tasks

Good benchmark tasks have:

- A realistic issue description.
- Existing public tests that cover normal behavior.
- Hidden tests that catch shallow or hardcoded fixes.
- A small-to-medium expected patch.
- Clear forbidden paths.
- No internet requirement unless the division explicitly allows it.
- No dependence on wall-clock randomness unless seeded.

## Recommended task mix

```text
35% bug fixes
25% features
15% refactors
10% performance tasks
10% test-writing tasks
5% multi-file integrations
```

## Validation

```bash
python3 -S -m caddy validate-task --task tasks/public/json_merge_patch
python3 -S -m caddy validate-suite --tasks-dir tasks
```

Validation now includes a **baseline hidden-test check** by default. The harness copies the starter repo, runs `hidden_commands`, and fails validation if the unmodified repo receives any hidden-test credit. This catches weak hidden assertions, Python-version drift, and tasks where the starter code is accidentally already correct.

For schema-only validation while drafting tasks:

```bash
python3 -S -m caddy validate-suite --tasks-dir tasks --skip-baseline-hidden
```

For slow hidden commands, adjust the per-command validation timeout:

```bash
python3 -S -m caddy validate-suite --tasks-dir tasks --baseline-timeout-seconds 2
```

## Hidden tests in this zip

The included hidden tests are visible because this is a self-contained starter kit. For a real tournament, ship task repos separately from private evaluator packs.

## Additional validation rules

- Use `{python}` in Python task commands instead of hardcoding `python`.
- `forbidden_patterns` are treated as regular expressions and are compiled during validation.
- Invalid forbidden regexes fail task validation instead of silently penalizing agents.
- When `allow_test_changes` is false, the evaluator automatically forbids modifications under `tests/`.

Example Python commands:

```json
{
  "public_commands": ["{python} -S -m unittest discover -s tests -p 'test_*.py'"],
  "hidden_commands": ["{python} -S -m unittest discover -s {hidden}/tests -p 'test_*.py'"],
  "static_commands": ["{python} -S -m compileall -q src tests"]
}
```


## Baseline hidden-test rule

A task is malformed if the unmodified starter repo passes any hidden command. Public tests may pass on the starter, and static checks usually should pass, but hidden tests are the scoring gate for the actual bug or feature.

When authoring a task, check three states:

1. Starter repo: public/static may pass, hidden must fully fail.
2. Intended solution: public/static/hidden should pass.
3. No-op patch: should receive zero hidden credit and zero quality credit.

## Corpus-quality metadata

When publishing a corpus, include a root-level `corpus_quality.json`. The leaderboard generator embeds this file into every leaderboard JSON export.

For early corpora, mark `provisional: true` and describe known signal limits such as shallow synthetic tasks, single-assertion hidden tests, or limited language coverage. This keeps caveats attached to result files instead of only living in documentation.

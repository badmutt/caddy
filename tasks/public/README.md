# Public Python Sample Pack

Included tasks:

| Task | Type | Focus |
|---|---|---|
| `json_merge_patch` | bug fix | JSON merge deletion semantics |
| `csv_numeric_summary` | feature | statistics and error handling |
| `url_normalizer` | bug fix | URL parsing and case preservation |

Run all public tasks with a no-op agent:

```bash
python3 -S -m caddy run-suite --tasks-dir tasks/public --agent "python3 -S examples/agents/no_op_agent.py" --out runs/noop-public
```

Run the supplied fixing agents one by one with `make demo-public`.

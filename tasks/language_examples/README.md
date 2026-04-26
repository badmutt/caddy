# Language Examples

This folder shows how to define non-Python tasks. The JavaScript example uses only Node's built-in `assert` module.

```bash
python3 -S -m caddy run \
  --task tasks/language_examples/javascript/query_params \
  --agent "python3 -S examples/agents/js_query_fix_agent.py" \
  --out runs/js-query-fix
```

Node must be installed to run the JavaScript task commands.

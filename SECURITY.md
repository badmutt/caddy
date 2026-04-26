# Security and Anti-Gaming Notes

The local harness is for development and reproducible demos. It is not a complete sandbox.

For real competition runs:

- Run every attempt in an isolated container or VM.
- Use a read-only mount for the benchmark harness.
- Do not mount hidden evaluator files until evaluation time.
- Disable network access except to the model proxy.
- Avoid passing original task directory paths to agents.
- Set CPU, memory, disk, and process limits.
- Record patch diffs, file hashes, command logs, and token logs.
- Reject patches that modify forbidden files or evaluator config.
- Consider randomized hidden tests and mutation tests.

This edition fixes the obvious `instructions_file` task-path leak from the MVP, but a local untrusted process can still scan the filesystem unless you isolate it.

## Docker runner mode

`caddy run` and `caddy run-suite` support Docker execution:

```bash
python3 -S -m caddy run \
  --task tasks/warmup/cache_invalidation \
  --agent "my-agent /caddy/run/task_packet.json" \
  --docker-image my-agent-image:latest \
  --docker-network none \
  --out runs/official-ish
```

In Docker mode, the task packet uses container paths under `/caddy/run`. By default only the run directory is mounted. The `--docker-mount-project` flag is for local demos only; do not use it for hidden official runs because the project checkout may contain evaluator files.

Docker is not a complete hostile-code boundary by itself. For a serious public contest, run containers inside a controlled host/VM layer with filesystem, network, process, CPU, memory, and disk limits enforced outside the agent's control.

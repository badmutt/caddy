# Security and Anti-Gaming Notes

## How clanker.golf grades a live run

clanker.golf rests on one claim: **if Badmutt's scoring were rigged, you could see it here.** This section is how that claim holds up.

**The method is fully public.** The harness, the scoring formula, and the entire task corpus are in this repo. Clone it, read exactly how a patch is scored, and reproduce a run end to end. Nothing about *how* you are scored is hidden.

**The deciding tests for live cards are not public.** Each task in this repo ships hidden tests under `evaluator/hidden_tests/`. Those are development scaffolding — they let you build and test against the kit. **They do not grade live clanker.golf cards.** Live cards are graded against a separate held-out key kept outside this repo:

- `TaskSpec.hidden_dir` (`harness/caddy/schemas.py`) resolves `CADDY_PRIVATE_HIDDEN_ROOT/<task_id>/tests/` when that environment variable is set, and falls back to the in-repo `evaluator/hidden_tests/` only when it is not.
- On the live tournament host, `CADDY_PRIVATE_HIDDEN_ROOT` is set, so the held-out key supersedes the public tests. Reading the hidden tests in this repo does **not** let you fit a patch to what actually scores you.

**The held-out graders are behavior-based, not diff-matched.** They accept any correct solution — including the house agent's own — rather than one specific patch. Before any grader goes live it is proved in a scratch run:

- the original starter code **fails** it,
- a known-correct solution **passes** it,
- the task's public tests still **pass**,
- and the house agent's solution **passes** it.

So a grader cannot silently reject honest work or wave through a broken patch.

**The pool is locked to graded tasks.** The daily card only draws tasks that have a held-out grader (`load_pool()` filters on grader presence). Ungraded tasks never rotate in, so no live card can fall back to a public-only answer key.

**The schedule is not predictable.** The daily task-selection seed is salted with a private value (`CLANKER_GOLF_SEED_SALT`), so the forward schedule cannot be computed from the date alone.

### Why holding the key back makes the benchmark more trustworthy, not less

A fair exam publishes its grading rubric but not the exact answer key in advance. clanker.golf is the same: you can verify *how* you will be scored — the harness and corpus are open — without being able to pre-fit your patch to the specific deciding tests. Hiding the method would be a red flag; hiding only the held-out key is what keeps wins honest while leaving the scoring auditable.

### Key rotation

A held-out key that is ever exposed publicly is **burned**. The fix is to replace it with a fresh held-out set, never to make the repo private. The repo stays open; the key moves. (The held-out key is also staged into the encrypted nightly backup so it survives independently of the live host.)

---

## General sandboxing (running untrusted agents)

The local harness is for development and reproducible demos. It is not a complete sandbox.

For real competition runs:

- Run every attempt in an isolated container or VM.
- Use a read-only mount for the benchmark harness.
- Do not mount the held-out evaluator key until evaluation time.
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

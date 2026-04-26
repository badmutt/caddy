# Official Runbook

This file describes the minimum process for running Caddy against untrusted agents.

## 1. Prepare task packs

- Public pack: repo snapshots, visible tests, issue text, metadata.
- Private evaluator pack: hidden tests, mutation tests, forbidden-pattern policy.
- Never mount the private evaluator pack during the agent phase.

## 2. Prepare agent image

Each competitor submits either:

- a Docker image with a fixed entrypoint, or
- a reproducible build recipe that produces the image.

The image should contain the agent and its dependencies, but not benchmark hidden files.

## 3. Run agent phase

Recommended command shape:

```bash
python3 -S -m caddy run \
  --task tasks/public/some_task \
  --agent "agent-entrypoint /caddy/run/task_packet.json" \
  --docker-image competitor-agent:sha \
  --docker-network none \
  --docker-cpus 2 \
  --docker-memory 4g \
  --out runs/competitor/some_task
```

Keep network disabled except for a controlled model gateway. If cloud models are allowed, provide only the gateway endpoint and proxy auth token.

## 4. Run evaluation phase

Evaluation should happen after the agent container exits, in a separate clean environment that mounts the private evaluator pack. The starter harness evaluates immediately for local convenience; hosted tournaments should separate the phases.

## 5. Reconcile token usage

Accept official token counts only from one of:

1. benchmark-controlled gateway logs,
2. provider/admin usage exports matched to run IDs,
3. provider-signed usage records.

Reject or mark unofficial any run where `usage_source="estimate"` appears in official Cloud Metered results.

## 6. Publish results

Publish:

- result JSON,
- patch diff,
- command logs,
- token summary,
- agent image digest,
- division config,
- task pack version,
- evaluator pack version hash.

Do not publish private hidden tests until the benchmark round is retired.

## Public reporting checklist for corpus 0.1.1+

Do not publish only one number. For the starter corpus, report:

1. hidden pass rate across all 32 tasks;
2. average Code Score on the 6 hand-crafted tasks separately;
3. median tokens per solved task across the full 32-task corpus;
4. average Efficiency Score, with the code-score floor caveat;
5. provisional Caddy composite score.

The generated leaderboard JSON carries `corpus_quality` and `caddy_composite_definition` blocks so this caveat stays attached to exported results.

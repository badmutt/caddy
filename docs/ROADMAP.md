# Roadmap

## Included in this full starter kit

- Patch-based evaluation on a fresh repo copy.
- Public, static, and hidden command groups.
- Token log schema and reader.
- Optional signed token log verification.
- Simple token proxy server for non-streaming demos.
- Code Score and Token Efficiency Score.
- Warmup, public Python, and JavaScript example tasks.
- Demo agents for each included task.
- Task validation commands.
- Suite runner.
- JSON/CSV/HTML leaderboard generation.
- Division configs.
- CI workflow template.
- Security, tournament, and submission docs.

## Still recommended for a serious public tournament

1. **Real isolation**
   - Docker/Firecracker/VM runner with hard resource caps.
   - No host filesystem scanning.
   - Hidden tests mounted only at evaluation time.

2. **Hardened model gateway**
   - Streaming support.
   - Provider-specific exact token accounting.
   - Server-side signed logs.
   - Per-agent rate limits and budgets.

3. **Bigger task packs**
   - Python bug-fix pack.
   - TypeScript or JavaScript full-stack pack.
   - Go/Rust systems pack.
   - Refactor-only pack.
   - Performance/regression pack.

4. **Anti-gaming hardening**
   - Mutation tests.
   - Randomized hidden tests with recorded seeds.
   - Dependency and network audit logs.
   - Static detection for test skipping and evaluator tampering.

5. **Public website**
   - Hosted leaderboards.
   - Diff viewer.
   - Downloadable run artifacts.
   - Per-task reliability charts.

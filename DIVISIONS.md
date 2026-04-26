# Divisions

Caddy can compare very different systems if they are separated into clear divisions.

## Suggested divisions

| Division | Model policy | Network policy | Notes |
|---|---|---|---|
| Local Only | Open weights or local models only | Off | Best for reproducibility. |
| Cloud Metered | Any declared provider through proxy | Proxy only | Main practical leaderboard. |
| OpenClaw Config | OpenClaw-based agents | Proxy only | Publish OpenClaw config and enabled tools. |
| No Scaffold | Single prompt or minimal wrapper | Proxy only | Measures model ability with little agent machinery. |
| Budget | Any model | Proxy only | Must stay under a fixed cost or token cap. |

Example JSON configs live in `configs/divisions/`.

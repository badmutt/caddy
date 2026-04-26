from __future__ import annotations

from pathlib import Path
from typing import Any
import argparse
import json
import statistics

from .evaluate import evaluate_patch
from .leaderboard import build_leaderboard, write_csv, write_html
from .runner import run_task
from .sandbox import docker_run_command_text
from .schemas import discover_tasks, load_task
from .suite import run_suite
from .tokens import read_token_log
from .validate import validate_suite, validate_task


def _print_run_summary(result: dict[str, Any]) -> None:
    ev = result["evaluation"]
    print(f"task: {ev['task_id']}")
    print(f"code_score: {ev['code_score']}")
    print(f"efficiency_score: {ev['efficiency_score']}")
    print(f"actual_tokens: {ev['actual_tokens']}")
    print(f"disqualified: {ev['disqualified']}")
    print(f"result_json: {Path(result['submission_dir']).parent / 'result.json'}")


def cmd_list(args: argparse.Namespace) -> int:
    tasks = discover_tasks(args.tasks_dir)
    if args.json:
        print(json.dumps([t.public_metadata() | {"task_dir": str(t.task_dir)} for t in tasks], indent=2))
        return 0
    for task in tasks:
        print(f"{task.task_id}\t{task.language}\t{task.task_type}\t{task.difficulty}\t{task.title}\t{task.task_dir}")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    task = load_task(args.task)
    result = run_task(
        task,
        args.agent,
        Path(args.out),
        signature_secret=args.token_secret,
        docker_image=args.docker_image,
        docker_network=args.docker_network,
        docker_cpus=args.docker_cpus,
        docker_memory=args.docker_memory,
        docker_mount_project=args.docker_mount_project,
    )
    _print_run_summary(result)
    return 0


def cmd_run_suite(args: argparse.Namespace) -> int:
    task_paths = args.task or None
    summary = run_suite(
        tasks_dir=args.tasks_dir if not task_paths else None,
        task_paths=task_paths,
        agent=args.agent,
        out_dir=args.out,
        signature_secret=args.token_secret,
        docker_image=args.docker_image,
        docker_network=args.docker_network,
        docker_cpus=args.docker_cpus,
        docker_memory=args.docker_memory,
        docker_mount_project=args.docker_mount_project,
    )
    print(json.dumps(summary, indent=2))
    return 0


def cmd_evaluate(args: argparse.Namespace) -> int:
    task = load_task(args.task)
    patch_text = Path(args.patch).read_text(encoding="utf-8")
    token_summary = read_token_log(args.token_log, signature_secret=args.token_secret) if args.token_log else None
    actual_tokens = token_summary.actual_tokens if token_summary else args.actual_tokens
    result = evaluate_patch(
        task=task,
        patch_text=patch_text,
        out_dir=Path(args.out),
        actual_tokens=actual_tokens,
    )
    out_path = Path(args.out) / "evaluation.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({
        "task_id": result["task_id"],
        "code_score": result["code_score"],
        "efficiency_score": result["efficiency_score"],
        "actual_tokens": result["actual_tokens"],
        "evaluation_json": str(out_path),
    }, indent=2))
    return 0


def cmd_summarize(args: argparse.Namespace) -> int:
    paths = [Path(p) for p in args.results]
    rows = []
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        ev = data.get("evaluation", data)
        rows.append({
            "path": str(path),
            "task_id": ev["task_id"],
            "code_score": ev["code_score"],
            "efficiency_score": ev["efficiency_score"],
            "actual_tokens": ev["actual_tokens"],
            "passed_hidden": ev["component_scores"]["hidden"] == 1.0,
        })

    avg_code = statistics.mean(r["code_score"] for r in rows) if rows else 0.0
    avg_eff = statistics.mean(r["efficiency_score"] for r in rows) if rows else 0.0
    solved_tokens = [r["actual_tokens"] for r in rows if r["code_score"] >= args.solved_threshold]
    median_solved_tokens = statistics.median(solved_tokens) if solved_tokens else 0
    pass_rate = sum(1 for r in rows if r["passed_hidden"]) / len(rows) if rows else 0.0

    composite = round((avg_code + (avg_eff / 2.0)) / 2.0, 4)
    summary = {
        "average_code_score": round(avg_code, 4),
        "average_efficiency_score": round(avg_eff, 4),
        "caddy_composite_score": composite,
        "caddy_composite_status": "provisional",
        "pass_rate": round(pass_rate, 4),
        "median_tokens_per_solved_task": median_solved_tokens,
        "runs": rows,
    }
    if args.out:
        Path(args.out).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


def cmd_leaderboard(args: argparse.Namespace) -> int:
    board = build_leaderboard(args.results, solved_threshold=args.solved_threshold, tasks_dir=args.tasks_dir)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(board, indent=2), encoding="utf-8")
    if args.csv:
        write_csv(board, args.csv)
    if args.html:
        write_html(board, args.html)
    print(json.dumps({
        "leaderboard_json": str(out),
        "leaderboard_html": args.html,
        "leaderboard_csv": args.csv,
        "agents": len(board["agent_leaderboard_by_code"]),
        "runs": len(board["runs"]),
        "composite_status": board.get("caddy_composite_definition", {}).get("status"),
        "corpus_provisional": board.get("corpus_quality", {}).get("provisional"),
    }, indent=2))
    return 0


def cmd_validate_task(args: argparse.Namespace) -> int:
    task, issues = validate_task(args.task, check_baseline_hidden=not args.skip_baseline_hidden, baseline_timeout_seconds=args.baseline_timeout_seconds)
    payload = {
        "task": task.public_metadata() | {"task_dir": str(task.task_dir)} if task else None,
        "issues": [i.as_dict() for i in issues],
        "ok": not any(i.level == "error" for i in issues),
    }
    print(json.dumps(payload, indent=2))
    return 0 if payload["ok"] else 1


def cmd_validate_suite(args: argparse.Namespace) -> int:
    payload = validate_suite(args.tasks_dir, check_baseline_hidden=not args.skip_baseline_hidden, baseline_timeout_seconds=args.baseline_timeout_seconds)
    print(json.dumps(payload, indent=2))
    return 0 if payload["error_count"] == 0 else 1


def cmd_docker_cmd(args: argparse.Namespace) -> int:
    print(docker_run_command_text(
        image=args.image,
        repo_root=args.repo_root,
        command=args.command_string,
        network=args.network,
        cpus=args.cpus,
        memory=args.memory,
        read_only=args.read_only,
    ))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="caddy")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List available tasks")
    p_list.add_argument("--tasks-dir", default="tasks")
    p_list.add_argument("--json", action="store_true")
    p_list.set_defaults(func=cmd_list)

    p_run = sub.add_parser("run", help="Run an agent on one task and score it")
    p_run.add_argument("--task", required=True, help="Path to task directory")
    p_run.add_argument("--agent", required=True, help="Agent command. It receives task_packet.json as argv[1].")
    p_run.add_argument("--out", required=True, help="Output run directory")
    p_run.add_argument("--token-secret", help="Optional HMAC secret for signed token logs")
    p_run.add_argument("--docker-image", help="Run the agent command inside this Docker image.")
    p_run.add_argument("--docker-network", default="none", help="Docker network mode for --docker-image runs; default: none.")
    p_run.add_argument("--docker-cpus", default="2")
    p_run.add_argument("--docker-memory", default="4g")
    p_run.add_argument("--docker-mount-project", action="store_true", help="Mount the current project read-only for demo agents. Do not use for official hidden runs.")
    p_run.set_defaults(func=cmd_run)

    p_suite = sub.add_parser("run-suite", help="Run an agent on multiple tasks")
    p_suite.add_argument("--tasks-dir", default="tasks")
    p_suite.add_argument("--task", action="append", help="Specific task path. Can be repeated; overrides --tasks-dir discovery.")
    p_suite.add_argument("--agent", required=True)
    p_suite.add_argument("--out", required=True)
    p_suite.add_argument("--token-secret")
    p_suite.add_argument("--docker-image", help="Run the agent command inside this Docker image.")
    p_suite.add_argument("--docker-network", default="none")
    p_suite.add_argument("--docker-cpus", default="2")
    p_suite.add_argument("--docker-memory", default="4g")
    p_suite.add_argument("--docker-mount-project", action="store_true", help="Mount the current project read-only for demo agents. Do not use for official hidden runs.")
    p_suite.set_defaults(func=cmd_run_suite)

    p_eval = sub.add_parser("evaluate", help="Evaluate an existing patch against a task")
    p_eval.add_argument("--task", required=True)
    p_eval.add_argument("--patch", required=True)
    p_eval.add_argument("--out", required=True)
    p_eval.add_argument("--token-log")
    p_eval.add_argument("--actual-tokens", type=int, default=0)
    p_eval.add_argument("--token-secret")
    p_eval.set_defaults(func=cmd_evaluate)

    p_sum = sub.add_parser("summarize", help="Summarize result.json files")
    p_sum.add_argument("results", nargs="+")
    p_sum.add_argument("--out")
    p_sum.add_argument("--solved-threshold", type=float, default=80.0)
    p_sum.set_defaults(func=cmd_summarize)

    p_board = sub.add_parser("leaderboard", help="Build JSON/HTML/CSV leaderboards from result files")
    p_board.add_argument("results", nargs="+")
    p_board.add_argument("--out", required=True)
    p_board.add_argument("--html")
    p_board.add_argument("--csv")
    p_board.add_argument("--solved-threshold", type=float, default=80.0)
    p_board.add_argument("--tasks-dir", default="tasks", help="Task corpus directory used to attach corpus_quality metadata to leaderboard JSON.")
    p_board.set_defaults(func=cmd_leaderboard)

    p_vt = sub.add_parser("validate-task", help="Validate one task directory")
    p_vt.add_argument("--task", required=True)
    p_vt.add_argument("--skip-baseline-hidden", action="store_true", help="Skip executing hidden tests against the unmodified starter repo.")
    p_vt.add_argument("--baseline-timeout-seconds", type=int, default=10, help="Per-command timeout for baseline hidden validation.")
    p_vt.set_defaults(func=cmd_validate_task)

    p_vs = sub.add_parser("validate-suite", help="Validate all tasks under a directory")
    p_vs.add_argument("--tasks-dir", default="tasks")
    p_vs.add_argument("--skip-baseline-hidden", action="store_true", help="Skip executing hidden tests against unmodified starter repos.")
    p_vs.add_argument("--baseline-timeout-seconds", type=int, default=10, help="Per-command timeout for baseline hidden validation.")
    p_vs.set_defaults(func=cmd_validate_suite)

    p_dc = sub.add_parser("docker-cmd", help="Print a Docker run command for manual sandboxed execution")
    p_dc.add_argument("--image", default="caddy:local")
    p_dc.add_argument("--repo-root", default=".")
    p_dc.add_argument("--command-string", default="make test")
    p_dc.add_argument("--network", default="none")
    p_dc.add_argument("--cpus", default="2")
    p_dc.add_argument("--memory", default="4g")
    p_dc.add_argument("--read-only", action="store_true")
    p_dc.set_defaults(func=cmd_docker_cmd)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)

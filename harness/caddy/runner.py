from __future__ import annotations

from pathlib import Path
from typing import Any
import json
import os
import shlex
import shutil
import subprocess
import sys
import time

from .evaluate import evaluate_patch
from .git_utils import collect_diff, file_hashes, init_baseline
from .schemas import TaskSpec
from .tokens import read_token_log


def _copy_repo(src: Path, dest: Path) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    ignore = shutil.ignore_patterns(".git", "__pycache__", "*.pyc", ".pytest_cache")
    shutil.copytree(src, dest, ignore=ignore)


def _agent_command(agent: str, *, base_dir: Path) -> list[str]:
    parts = shlex.split(agent)
    resolved: list[str] = []
    for part in parts:
        candidate = (base_dir / part).resolve()
        if not part.startswith("-") and candidate.exists():
            resolved.append(str(candidate))
        else:
            resolved.append(part)
    if len(resolved) == 1 and resolved[0].endswith(".py"):
        return [sys.executable, resolved[0]]
    return resolved


def _containerize_packet_paths(packet: dict[str, Any]) -> dict[str, Any]:
    container_packet = dict(packet)
    container_packet["repo_dir"] = "/caddy/run/work/repo"
    container_packet["instructions_file"] = "/caddy/run/work/ISSUE.md"
    container_packet["output_dir"] = "/caddy/run/submission"
    return container_packet


def _docker_command(
    *,
    image: str,
    agent: str,
    out_dir: Path,
    network: str,
    cpus: str,
    memory: str,
    mount_project: bool,
) -> list[str]:
    cmd = [
        "docker", "run", "--rm",
        "--network", network,
        "--cpus", cpus,
        "--memory", memory,
        "-v", f"{out_dir}:/caddy/run",
    ]
    if mount_project:
        cmd.extend(["-v", f"{Path.cwd().resolve()}:/caddy/project:ro", "-w", "/caddy/project"])
    else:
        cmd.extend(["-w", "/caddy/run/work/repo"])
    # The agent command runs inside the container and receives the container-path
    # packet. For official runs, bake the agent into the image and do not mount
    # the benchmark project, which may contain hidden task packs.
    cmd.extend([image, "bash", "-lc", f"{agent} /caddy/run/task_packet.json"])
    return cmd


def run_task(
    task: TaskSpec,
    agent: str,
    out_dir: Path,
    *,
    signature_secret: str | None = None,
    docker_image: str | None = None,
    docker_network: str = "none",
    docker_cpus: str = "2",
    docker_memory: str = "4g",
    docker_mount_project: bool = False,
) -> dict[str, Any]:
    out_dir = Path(out_dir).resolve()
    work_repo = out_dir / "work" / "repo"
    safe_issue = out_dir / "work" / "ISSUE.md"
    submission_dir = out_dir / "submission"
    eval_dir = out_dir / "eval"
    submission_dir.mkdir(parents=True, exist_ok=True)
    safe_issue.parent.mkdir(parents=True, exist_ok=True)

    _copy_repo(task.repo_dir, work_repo)
    safe_issue.write_text(task.instructions, encoding="utf-8")
    init_baseline(work_repo)

    packet = {
        "task_id": task.task_id,
        "title": task.title,
        "language": task.language,
        "task_type": task.task_type,
        "difficulty": task.difficulty,
        "tags": task.tags,
        "repo_dir": str(work_repo),
        "instructions": task.instructions,
        # This is a safe copied file, not the real task directory. The MVP leaked
        # the original task path here; this version avoids that obvious hidden-test leak.
        "instructions_file": str(safe_issue),
        "token_soft_budget": task.token_budget,
        "deadline_seconds": task.timeout_seconds,
        "output_dir": str(submission_dir),
        "public_commands": task.public_commands,
        "allow_network": task.allow_network,
        "allow_test_changes": task.allow_test_changes,
    }
    packet_path = out_dir / "task_packet.json"
    packet_path.parent.mkdir(parents=True, exist_ok=True)
    if docker_image:
        packet_path.write_text(json.dumps(_containerize_packet_paths(packet), indent=2), encoding="utf-8")
        cmd = _docker_command(
            image=docker_image,
            agent=agent,
            out_dir=out_dir,
            network=docker_network,
            cpus=docker_cpus,
            memory=docker_memory,
            mount_project=docker_mount_project,
        )
    else:
        packet_path.write_text(json.dumps(packet, indent=2), encoding="utf-8")
        cmd = _agent_command(agent, base_dir=Path.cwd()) + [str(packet_path)]

    env = os.environ.copy()
    if signature_secret:
        env["CADDY_TOKEN_SECRET"] = signature_secret

    start = time.time()
    try:
        proc = subprocess.run(
            cmd,
            cwd=work_repo,
            text=True,
            capture_output=True,
            timeout=task.timeout_seconds,
            env=env,
        )
        timed_out = False
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        proc = subprocess.CompletedProcess(
            args=cmd,
            returncode=124,
            stdout=stdout,
            stderr=stderr + f"\nAgent timed out after {task.timeout_seconds}s",
        )
        timed_out = True
    wall_time = time.time() - start

    patch_path = submission_dir / "patch.diff"
    if not patch_path.exists():
        patch_path.write_text(collect_diff(work_repo), encoding="utf-8")
    patch_text = patch_path.read_text(encoding="utf-8")

    token_summary = read_token_log(submission_dir / "run_log.ndjson", signature_secret=signature_secret)
    evaluation = evaluate_patch(
        task=task,
        patch_text=patch_text,
        out_dir=eval_dir,
        actual_tokens=token_summary.actual_tokens,
    )

    result = {
        "schema_version": "1.0",
        "task_id": task.task_id,
        "task": task.public_metadata(),
        "agent": agent,
        "agent_command": cmd,
        "sandbox": {
            "docker_image": docker_image,
            "docker_network": docker_network if docker_image else None,
            "docker_cpus": docker_cpus if docker_image else None,
            "docker_memory": docker_memory if docker_image else None,
            "docker_mount_project": docker_mount_project if docker_image else None,
        },
        "agent_returncode": proc.returncode,
        "agent_timed_out": timed_out,
        "agent_stdout_tail": (proc.stdout or "")[-4000:],
        "agent_stderr_tail": (proc.stderr or "")[-4000:],
        "wall_time_seconds": round(wall_time, 3),
        "submission_dir": str(submission_dir),
        "patch_path": str(patch_path),
        "token_summary": token_summary.as_dict(),
        "work_repo_hashes_after_agent": file_hashes(work_repo),
        "evaluation": evaluation,
    }
    (out_dir / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result

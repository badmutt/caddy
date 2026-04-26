from __future__ import annotations

from pathlib import Path
import shlex


def docker_run_command(
    *,
    image: str,
    repo_root: str | Path,
    command: str,
    network: str = "none",
    cpus: str = "2",
    memory: str = "4g",
    read_only: bool = False,
) -> list[str]:
    repo_root = Path(repo_root).resolve()
    cmd = [
        "docker", "run", "--rm",
        "--network", network,
        "--cpus", cpus,
        "--memory", memory,
        "-v", f"{repo_root}:/workspace",
        "-w", "/workspace",
    ]
    if read_only:
        cmd.append("--read-only")
    cmd.extend([image, "bash", "-lc", command])
    return cmd


def docker_run_command_text(**kwargs: object) -> str:
    return " ".join(shlex.quote(part) for part in docker_run_command(**kwargs))

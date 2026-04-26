from __future__ import annotations

from pathlib import Path
from typing import Any
import json

from .runner import run_task
from .schemas import discover_tasks, load_task


def run_suite(
    *,
    tasks_dir: str | Path | None = None,
    task_paths: list[str | Path] | None = None,
    agent: str,
    out_dir: str | Path,
    signature_secret: str | None = None,
    docker_image: str | None = None,
    docker_network: str = "none",
    docker_cpus: str = "2",
    docker_memory: str = "4g",
    docker_mount_project: bool = False,
) -> dict[str, Any]:
    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    if task_paths:
        tasks = [load_task(p) for p in task_paths]
    elif tasks_dir:
        tasks = discover_tasks(tasks_dir)
    else:
        raise ValueError("run_suite requires tasks_dir or task_paths")

    runs = []
    for task in tasks:
        safe_id = task.task_id.replace("/", "_")
        run_out = out_dir / safe_id
        result = run_task(
            task,
            agent,
            run_out,
            signature_secret=signature_secret,
            docker_image=docker_image,
            docker_network=docker_network,
            docker_cpus=docker_cpus,
            docker_memory=docker_memory,
            docker_mount_project=docker_mount_project,
        )
        runs.append({
            "task_id": task.task_id,
            "result_path": str(run_out / "result.json"),
            "code_score": result["evaluation"]["code_score"],
            "efficiency_score": result["evaluation"]["efficiency_score"],
        })

    summary = {"agent": agent, "task_count": len(tasks), "runs": runs}
    (out_dir / "suite_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary

from __future__ import annotations

from pathlib import Path
from typing import Any
import os
import shutil
import subprocess
import sys
import time

from .git_utils import apply_patch, changed_files as git_changed_files, init_baseline, parse_changed_files_from_patch
from .schemas import TaskSpec
from .scoring import (
    CommandResult,
    code_score,
    efficiency_score,
    forbidden_path_violation,
    group_score,
    quality_score,
)


def _copy_repo(src: Path, dest: Path) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    ignore = shutil.ignore_patterns(".git", "__pycache__", "*.pyc", ".pytest_cache")
    shutil.copytree(src, dest, ignore=ignore)


def _format_command(command: str, *, repo: Path, task: TaskSpec, out: Path) -> str:
    return command.format(
        repo=str(repo),
        task=str(task.task_dir),
        hidden=str(task.hidden_dir),
        out=str(out),
        python=sys.executable,
    )


def run_command(name: str, command: str, cwd: Path, timeout: int, env_extra: dict[str, str] | None = None) -> CommandResult:
    env = os.environ.copy()
    if env_extra:
        env.update(env_extra)
    start = time.time()
    try:
        proc = subprocess.run(
            command,
            cwd=cwd,
            shell=True,
            text=True,
            capture_output=True,
            timeout=timeout,
            env=env,
        )
        duration = time.time() - start
        return CommandResult(
            name=name,
            command=command,
            passed=proc.returncode == 0,
            returncode=proc.returncode,
            stdout=proc.stdout,
            stderr=proc.stderr,
            duration_seconds=duration,
        )
    except subprocess.TimeoutExpired as exc:
        duration = time.time() - start
        stdout = exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        return CommandResult(
            name=name,
            command=command,
            passed=False,
            returncode=124,
            stdout=stdout,
            stderr=stderr + f"\nTimed out after {timeout}s",
            duration_seconds=duration,
        )


def evaluate_patch(
    *,
    task: TaskSpec,
    patch_text: str,
    out_dir: Path,
    actual_tokens: int = 0,
) -> dict[str, Any]:
    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    eval_repo = out_dir / "repo"
    _copy_repo(task.repo_dir, eval_repo)
    init_baseline(eval_repo)

    apply_error = None
    post_apply_changed_files: list[str] = []
    try:
        apply_patch(eval_repo, patch_text)
        post_apply_changed_files = git_changed_files(eval_repo)
    except Exception as exc:  # noqa: BLE001 - evaluator should return structured failure
        apply_error = str(exc)

    patch_header_files = parse_changed_files_from_patch(patch_text)
    changed_files = sorted(set(patch_header_files) | set(post_apply_changed_files))
    path_violations = forbidden_path_violation(changed_files, task.effective_forbidden_modified_paths)
    disqualified = bool(path_violations) or apply_error is not None

    env_extra = {
        "PYTHONPATH": os.pathsep.join([
            str(eval_repo / "src"),
            str(eval_repo),
            os.environ.get("PYTHONPATH", ""),
        ])
    }

    public_results: list[CommandResult] = []
    static_results: list[CommandResult] = []
    hidden_results: list[CommandResult] = []

    if apply_error is None:
        for i, cmd in enumerate(task.public_commands, 1):
            public_results.append(run_command(
                f"public_{i}",
                _format_command(cmd, repo=eval_repo, task=task, out=out_dir),
                eval_repo,
                timeout=max(30, task.timeout_seconds),
                env_extra=env_extra,
            ))
        for i, cmd in enumerate(task.static_commands, 1):
            static_results.append(run_command(
                f"static_{i}",
                _format_command(cmd, repo=eval_repo, task=task, out=out_dir),
                eval_repo,
                timeout=max(30, task.timeout_seconds),
                env_extra=env_extra,
            ))
        for i, cmd in enumerate(task.hidden_commands, 1):
            hidden_results.append(run_command(
                f"hidden_{i}",
                _format_command(cmd, repo=eval_repo, task=task, out=out_dir),
                eval_repo,
                timeout=max(30, task.timeout_seconds),
                env_extra=env_extra,
            ))

    q_score, q_details = quality_score(
        patch_text=patch_text,
        changed_files=changed_files,
        max_patch_lines=task.max_patch_lines,
        max_changed_files=task.max_changed_files,
        forbidden_patterns=task.forbidden_patterns,
    )

    public_score = group_score(public_results)
    static_score = group_score(static_results)
    hidden_score = group_score(hidden_results)
    c_score = code_score(
        hidden_score=hidden_score,
        public_score=public_score,
        static_score=static_score,
        quality=q_score,
        disqualified=disqualified,
    )
    e_score = efficiency_score(c_score, task.token_budget, actual_tokens)

    result = {
        "task_id": task.task_id,
        "title": task.title,
        "language": task.language,
        "task_type": task.task_type,
        "difficulty": task.difficulty,
        "tags": task.tags,
        "disqualified": disqualified,
        "disqualification_reasons": {
            "apply_error": apply_error,
            "forbidden_path_violations": path_violations,
        },
        "changed_files": changed_files,
        "patch_header_files": patch_header_files,
        "post_apply_changed_files": post_apply_changed_files,
        "component_scores": {
            "hidden": round(hidden_score, 4),
            "public": round(public_score, 4),
            "static": round(static_score, 4),
            "quality": round(q_score, 4),
        },
        "code_score": c_score,
        "efficiency_score": e_score,
        "actual_tokens": actual_tokens,
        "token_budget": task.token_budget,
        "quality_details": q_details,
        "commands": {
            "public": [r.as_dict() for r in public_results],
            "static": [r.as_dict() for r in static_results],
            "hidden": [r.as_dict() for r in hidden_results],
        },
    }
    (out_dir / "evaluation.json").write_text(__import__("json").dumps(result, indent=2), encoding="utf-8")
    return result

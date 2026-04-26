from __future__ import annotations

from pathlib import Path
import subprocess


class GitError(RuntimeError):
    pass


def run_git(args: list[str], cwd: Path, input_text: str | None = None) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["git", *args],
        cwd=cwd,
        text=True,
        input=input_text,
        capture_output=True,
    )
    if result.returncode != 0:
        raise GitError(
            f"git {' '.join(args)} failed in {cwd}\nSTDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
        )
    return result


def init_baseline(repo_dir: Path) -> None:
    run_git(["init", "-q"], repo_dir)
    run_git(["config", "user.email", "caddy@example.invalid"], repo_dir)
    run_git(["config", "user.name", "Caddy"], repo_dir)
    run_git(["add", "-A"], repo_dir)
    run_git(["commit", "-q", "-m", "baseline"], repo_dir)


def collect_diff(repo_dir: Path) -> str:
    return run_git(["diff", "--binary", "HEAD"], repo_dir).stdout


def changed_files(repo_dir: Path) -> list[str]:
    out = run_git(["diff", "--name-only", "HEAD"], repo_dir).stdout
    return [line.strip() for line in out.splitlines() if line.strip()]


def file_hashes(repo_dir: Path) -> dict[str, str]:
    import hashlib

    hashes: dict[str, str] = {}
    for path in sorted(repo_dir.rglob("*")):
        if path.is_file() and ".git" not in path.parts:
            rel = path.relative_to(repo_dir).as_posix()
            hashes[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return hashes


def apply_patch(repo_dir: Path, patch_text: str) -> None:
    if not patch_text.strip():
        return
    run_git(["apply", "--binary", "--whitespace=nowarn", "-"], repo_dir, input_text=patch_text)


def parse_changed_files_from_patch(patch_text: str) -> list[str]:
    files: set[str] = set()
    for line in patch_text.splitlines():
        if line.startswith("diff --git "):
            parts = line.split()
            if len(parts) >= 4:
                for raw_path in (parts[2], parts[3]):
                    path = raw_path[2:] if raw_path.startswith(("a/", "b/")) else raw_path
                    if path != "/dev/null":
                        files.add(path)
        elif line.startswith("+++ ") or line.startswith("--- "):
            raw_path = line.split(maxsplit=1)[1]
            path = raw_path[2:] if raw_path.startswith(("a/", "b/")) else raw_path
            if path != "/dev/null":
                files.add(path)
    return sorted(files)

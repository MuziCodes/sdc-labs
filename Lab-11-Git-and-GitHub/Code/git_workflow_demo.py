"""Lab 11 Git & GitHub Workflow Simulator.

Demonstrates the complete branch-commit-push-merge-pull lifecycle from
``Lab 11_ Github Lab.pdf`` inside an auto-cleaned temporary directory using
a local bare Git repository as ``origin`` (never touching external remotes).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import shutil
import subprocess  # nosec B404 - static list-arg git CLI calls only
import tempfile


GIT_USER_NAME = "Muzammil Ahmed"
GIT_USER_EMAIL = "muzidxb1@gmail.com"


@dataclass(frozen=True)
class WorkflowDemoResult:
    """Structured summary returned by :func:`run_workflow_demo`."""

    temp_root: str
    temp_dir_cleaned: bool
    feature_branch: str
    main_commit_count: int
    branches: list[str]
    final_files: list[str]
    graph_log: str
    steps: list[str]


def _resolve_git() -> str:
    """Locate the ``git`` binary or raise ``RuntimeError`` if missing."""
    git_bin = shutil.which("git")
    if not git_bin:
        raise RuntimeError("git executable not found on PATH.")
    return git_bin


def _run_git(
    git_bin: str,
    cwd: Path,
    args: list[str],
) -> str:
    """Execute a safe static-argument git command and return stdout."""
    proc = subprocess.run(  # nosec B603 - explicit list args, no shell
        [git_bin, *args],
        cwd=str(cwd),
        shell=False,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return proc.stdout.strip()


def _configure_identity(git_bin: str, repo_dir: Path) -> None:
    """Configure repository-local git author metadata."""
    _run_git(git_bin, repo_dir, ["config", "user.name", GIT_USER_NAME])
    _run_git(git_bin, repo_dir, ["config", "user.email", GIT_USER_EMAIL])


def _seed_remote_repo(
    git_bin: str,
    base_dir: Path,
    bare_remote: Path,
) -> None:
    """Initialize bare remote and push initial ``main`` commit."""
    _run_git(git_bin, base_dir, ["init", "--bare", "-b", "main", "origin.git"])
    seed_dir = base_dir / "seed-init"
    seed_dir.mkdir(parents=True, exist_ok=True)
    _run_git(git_bin, seed_dir, ["init", "-b", "main"])
    _configure_identity(git_bin, seed_dir)
    (seed_dir / "README.md").write_text(
        "# SCD-Labs Demo\n\nInitial repository for Lab 11 workflow demo.\n",
        encoding="utf-8",
    )
    (seed_dir / ".gitignore").write_text(
        "__pycache__/\n*.py[cod]\n.venv/\n",
        encoding="utf-8",
    )
    _run_git(git_bin, seed_dir, ["add", "."])
    _run_git(
        git_bin,
        seed_dir,
        ["commit", "-m", "Initial commit: README and .gitignore"],
    )
    _run_git(
        git_bin,
        seed_dir,
        ["remote", "add", "origin", str(bare_remote)],
    )
    _run_git(git_bin, seed_dir, ["push", "-u", "origin", "main"])


def _simulate_upstream_commit(
    git_bin: str,
    base_dir: Path,
    bare_remote: Path,
) -> None:
    """Simulate an upstream file committed directly on remote ``main``."""
    upstream_dir = base_dir / "upstream-clone"
    _run_git(
        git_bin,
        base_dir,
        ["clone", str(bare_remote), upstream_dir.name],
    )
    _configure_identity(git_bin, upstream_dir)
    (upstream_dir / "upstream_note.txt").write_text(
        "Upstream update committed on main (Step 8-10 of GitHub Lab).\n",
        encoding="utf-8",
    )
    _run_git(git_bin, upstream_dir, ["add", "."])
    _run_git(
        git_bin,
        upstream_dir,
        ["commit", "-m", "docs: add upstream_note.txt on main"],
    )
    _run_git(git_bin, upstream_dir, ["push", "origin", "main"])


def run_workflow_demo(verbose: bool = True) -> WorkflowDemoResult:
    """Run the complete Lab 11 Git & GitHub workflow in a temp directory."""
    git_bin = _resolve_git()
    steps: list[str] = []
    feature_branch = "feature/lab-update"

    with tempfile.TemporaryDirectory(prefix="scd_lab11_demo_") as tmp_name:
        base_dir = Path(tmp_name)
        bare_remote = base_dir / "origin.git"

        _seed_remote_repo(git_bin, base_dir, bare_remote)
        steps.append("1. Created bare remote 'origin.git' with initial main")

        work_dir = base_dir / "SCD-Labs-local"
        _run_git(
            git_bin,
            base_dir,
            ["clone", str(bare_remote), work_dir.name],
        )
        _configure_identity(git_bin, work_dir)
        steps.append("2. Cloned origin into local workspace SCD-Labs-local")

        _run_git(git_bin, work_dir, ["checkout", "-b", feature_branch])
        (work_dir / "lab11_notes.txt").write_text(
            "Lab 11 feature branch update by Muzammil Ahmed (24sp-038-se).\n",
            encoding="utf-8",
        )
        _run_git(git_bin, work_dir, ["add", "."])
        _run_git(
            git_bin,
            work_dir,
            ["commit", "-m", "feat(lab11): add lab11_notes.txt on branch"],
        )
        _run_git(
            git_bin,
            work_dir,
            ["push", "-u", "origin", feature_branch],
        )
        steps.append(
            f"3. Committed on '{feature_branch}' and pushed -u to origin"
        )

        _simulate_upstream_commit(git_bin, base_dir, bare_remote)
        steps.append("4. Simulated upstream commit on remote main branch")

        _run_git(git_bin, work_dir, ["checkout", "main"])
        _run_git(git_bin, work_dir, ["pull", "origin", "main"])
        steps.append("5. Checked out main and ran git pull origin main")

        merge_msg = (
            f"Merge pull request #1 from Muzammil/{feature_branch}"
        )
        _run_git(
            git_bin,
            work_dir,
            ["merge", "--no-ff", feature_branch, "-m", merge_msg],
        )
        _run_git(git_bin, work_dir, ["push", "origin", "main"])
        steps.append("6. Merged feature branch via --no-ff and pushed main")

        graph_log = _run_git(
            git_bin,
            work_dir,
            ["log", "--graph", "--oneline", "--decorate", "--all"],
        )
        commit_count_str = _run_git(
            git_bin,
            work_dir,
            ["rev-list", "--count", "main"],
        )
        raw_branches = _run_git(git_bin, work_dir, ["branch", "-a"])
        branches = [
            line.strip().lstrip("* ")
            for line in raw_branches.splitlines()
            if line.strip()
        ]
        tracked = _run_git(git_bin, work_dir, ["ls-files"]).splitlines()

    temp_cleaned = not Path(tmp_name).exists()
    steps.append(f"7. Auto-cleaned temp workspace: {temp_cleaned}")

    result = WorkflowDemoResult(
        temp_root=tmp_name,
        temp_dir_cleaned=temp_cleaned,
        feature_branch=feature_branch,
        main_commit_count=int(commit_count_str),
        branches=branches,
        final_files=sorted(tracked),
        graph_log=graph_log,
        steps=steps,
    )

    if verbose:
        _print_demo_report(result)
    return result


def _print_demo_report(result: WorkflowDemoResult) -> None:
    """Print human-readable workflow execution summary."""
    print("=== Lab 11 Git & GitHub Workflow Simulation ===")
    for step in result.steps:
        print(step)
    print(f"Main commit count : {result.main_commit_count}")
    print(f"Final tracked     : {', '.join(result.final_files)}")
    print("Commit graph:")
    print(result.graph_log)


def main() -> None:
    """CLI entrypoint for the Lab 11 Git workflow demonstration."""
    run_workflow_demo(verbose=True)


if __name__ == "__main__":
    main()

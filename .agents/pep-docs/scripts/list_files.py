#!/usr/bin/env python3
"""List the Python files a PEP documentation pass must cover.

Two scopes, always chosen explicitly by the caller:

* ``branch``  - files added or modified on the current branch compared with a
  base branch (committed changes, uncommitted changes and untracked files).
* ``project`` - every Python file in the repository (or directory tree).

Usage::

    python list_files.py --scope branch [--base main] [--root .]
    python list_files.py --scope project [--root .]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

EXCLUDED_DIRS = {
    ".git", ".hg", ".venv", "venv", "env", ".env", "__pycache__", ".tox",
    ".mypy_cache", ".pytest_cache", ".ruff_cache", "build", "dist",
    "node_modules", "site-packages", ".eggs",
}
BASE_CANDIDATES = ("origin/main", "origin/master", "main", "master", "origin/develop", "develop")


def git(root: Path, *args: str) -> str:
    """Run a git command in ``root`` and return its stdout."""
    result = subprocess.run(
        ["git", *args], cwd=root, capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout


def detect_base(root: Path) -> str:
    """Return the first existing candidate base branch, or raise."""
    for candidate in BASE_CANDIDATES:
        try:
            git(root, "rev-parse", "--verify", "--quiet", candidate)
            return candidate
        except RuntimeError:
            continue
    raise RuntimeError(
        "Could not detect a base branch. Pass it explicitly with --base <branch>."
    )


def is_excluded(path: str) -> bool:
    """Return True when ``path`` lives inside an excluded directory."""
    return any(part in EXCLUDED_DIRS for part in Path(path).parts)


def branch_files(root: Path, base: str | None) -> tuple[str, list[dict]]:
    """Return ``(base, entries)`` for files new/modified versus ``base``."""
    base = base or detect_base(root)
    merge_base = git(root, "merge-base", base, "HEAD").strip()
    entries: dict[str, str] = {}

    # Committed + uncommitted tracked changes versus the merge-base.
    diff = git(root, "diff", "--name-status", "-M", "--diff-filter=ACMR", merge_base)
    for line in diff.splitlines():
        parts = line.split("\t")
        status, path = parts[0][0], parts[-1]  # for renames, parts[-1] is the new path
        entries[path] = {"A": "added", "C": "added", "M": "modified", "R": "renamed"}[status]

    # Untracked files that are not ignored.
    untracked = git(root, "ls-files", "--others", "--exclude-standard")
    for path in untracked.splitlines():
        entries.setdefault(path, "added")

    result = [
        {"path": p, "status": s}
        for p, s in sorted(entries.items())
        if p.endswith(".py") and not is_excluded(p) and (root / p).is_file()
    ]
    return base, result


def project_files(root: Path) -> list[dict]:
    """Return every Python file under ``root`` (git-aware, with a fallback walk)."""
    try:
        tracked = git(root, "ls-files", "--cached", "--others", "--exclude-standard", "*.py")
        paths = [p for p in tracked.splitlines() if (root / p).is_file()]
    except (RuntimeError, FileNotFoundError):
        paths = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in EXCLUDED_DIRS]
            for name in filenames:
                if name.endswith(".py"):
                    paths.append(str((Path(dirpath) / name).relative_to(root)))
    return [
        {"path": p, "status": "project"}
        for p in sorted(set(paths))
        if not is_excluded(p)
    ]


def main() -> int:
    """Parse arguments and print the list of files."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--scope", required=True, choices=["branch", "project"],
                        help="'branch' = new/modified files vs base; 'project' = all files")
    parser.add_argument("--base", help="Base branch for --scope branch (auto-detected if omitted)")
    parser.add_argument("--root", default=".", help="Repository / project root (default: .)")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of plain text")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    try:
        if args.scope == "branch":
            base, files = branch_files(root, args.base)
            header = f"# scope=branch base={base}"
        else:
            files = project_files(root)
            header = "# scope=project"
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps({"header": header, "files": files}, indent=2))
    else:
        print(header)
        for entry in files:
            print(f"{entry['status']:<9} {entry['path']}")
        print(f"# {len(files)} file(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

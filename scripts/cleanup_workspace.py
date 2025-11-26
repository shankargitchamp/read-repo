#!/usr/bin/env python3
"""
Safe cleanup utility for the workspace.

Usage:
  - Dry run (default): python3 cleanup_workspace.py
  - Apply changes:      python3 cleanup_workspace.py --apply
  - Limit to path:      python3 cleanup_workspace.py --path path/to/dir

This script removes common unnecessary files and folders such as:
  - __pycache__ directories and *.pyc files
  - .pytest_cache, .mypy_cache, .cache
  - .ipynb_checkpoints
  - .DS_Store
  - .coverage
  - build/, dist/, *.egg-info
  - node_modules/
  - virtualenv folders named venv/ or .venv/
  - *.log

The default mode is a dry-run which prints what would be removed. Use --apply to actually delete.
"""
import argparse
import fnmatch
import os
import shutil
from pathlib import Path
import sys

COMMON_DIR_NAMES = {
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".cache",
    ".ipynb_checkpoints",
    "node_modules",
    "build",
    "dist",
    "venv",
    ".venv",
}

COMMON_FILE_PATTERNS = [
    "*.pyc",
    "*.pyo",
    "*.log",
    ".DS_Store",
    ".coverage",
]

EXCLUDE_DIRS = {" .git", " .github"}


def find_candidates(base_path: Path):
    dirs_to_remove = set()
    files_to_remove = set()

    for root, dirs, files in os.walk(base_path):
        # skip .git to avoid disturbing repository metadata
        if ".git" in root.split(os.sep):
            continue

        # check directories
        for d in list(dirs):
            if d in COMMON_DIR_NAMES:
                dirs_to_remove.add(Path(root) / d)
        
        # check files
        for pattern in COMMON_FILE_PATTERNS:
            for f in fnmatch.filter(files, pattern):
                files_to_remove.add(Path(root) / f)

    return sorted(dirs_to_remove), sorted(files_to_remove)


def remove_paths(dirs, files, apply_changes: bool):
    removed = {"dirs": [], "files": [], "errors": []}

    for d in dirs:
        try:
            if apply_changes:
                shutil.rmtree(d)
            removed["dirs"].append(str(d))
        except Exception as e:
            removed["errors"].append((str(d), str(e)))

    for f in files:
        try:
            if apply_changes:
                f.unlink()
            removed["files"].append(str(f))
        except Exception as e:
            removed["errors"].append((str(f), str(e)))

    return removed


def print_summary(removed, apply_changes: bool):
    mode = "APPLY" if apply_changes else "DRY-RUN"
    print(f"\nWorkspace cleanup ({mode}) summary:")
    print(f"  Directories matched: {len(removed['dirs'])}")
    print(f"  Files matched:       {len(removed['files'])}")
    if removed["errors"]:
        print(f"  Errors:              {len(removed['errors'])}")
        for e in removed["errors"]:
            print(f"    - {e[0]} -> {e[1]}")
    else:
        print("  Errors:              0")

    if not apply_changes:
        print('\nRun with --apply to actually delete the above items.')


def main():
    parser = argparse.ArgumentParser(description="Safe workspace cleanup utility")
    parser.add_argument("--apply", action="store_true", help="Actually delete matched files/directories")
    parser.add_argument("--path", default='.', help="Base path to run cleanup (default: current directory)")
    args = parser.parse_args()

    base = Path(args.path).resolve()
    if not base.exists():
        print(f"Path not found: {base}")
        sys.exit(2)

    print(f"Scanning: {base}")
    dirs, files = find_candidates(base)

    if not dirs and not files:
        print("No common unnecessary files or directories found.")
        return

    print('\nMatched directories:')
    for d in dirs:
        print(f"  - {d}")

    print('\nMatched files:')
    for f in files:
        print(f"  - {f}")

    removed = remove_paths(dirs, files, args.apply)
    print_summary(removed, args.apply)


if __name__ == '__main__':
    main()

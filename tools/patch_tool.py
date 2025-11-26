# tools/patch_tool.py
"""
Apply patch file to a repo copy using git apply (safe dry-run first).
"""

import tempfile
import shutil
import os
import subprocess
import re

def apply_patch_copy(base_repo: str, patch_file: str):
    tmpdir = tempfile.mkdtemp(prefix="patch_")
    dst = os.path.join(tmpdir, "repo")
    shutil.copytree(base_repo, dst)
    try:
        # git init/commit so git apply can work
        subprocess.run(["git", "init"], cwd=dst, check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["git", "add", "."], cwd=dst, check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["git", "commit", "-m", "initial"], cwd=dst, check=True, stdout=subprocess.DEVNULL)
        # dry-run apply first
        subprocess.run(["git", "apply", "--check", os.path.abspath(patch_file)], cwd=dst, check=True)
        subprocess.run(["git", "apply", os.path.abspath(patch_file)], cwd=dst, check=True)
        return dst
    except subprocess.CalledProcessError as e:
        # git apply failed — try to apply a simple custom patch format ("*** Update File: <path>" blocks)
        try:
            apply_custom_patch(dst, patch_file)
            return dst
        except Exception:
            shutil.rmtree(tmpdir, ignore_errors=True)
            raise


def apply_custom_patch(dst_repo: str, patch_file: str):
    """
    Fallback simple patch applier for the project's `*** Begin Patch` format.
    It supports blocks like:

    *** Update File: path/to/file
    @@
    -old line
    -old line
    +new line
    +new line

    This implementation finds the first occurrence of the consecutive sequence of
    removed lines in the target file and replaces it with the added lines.
    """
    with open(patch_file, 'r', encoding='utf-8') as f:
        text = f.read()

    # Split into blocks for each file
    file_blocks = re.split(r"\*\*\*\s+(?:Begin Patch|Update File):", text)
    # The first chunk may be empty if file starts with marker
    for block in file_blocks:
        if not block.strip():
            continue

        # Find "Update File: <path>" style header inside block
        m = re.search(r"Update File:\s*(.+)", block)
        if not m:
            continue
        rel_path = m.group(1).strip()
        # Normalize path
        rel_path = rel_path.replace('\\\r', '').strip()
        target_path = os.path.join(dst_repo, rel_path)
        if not os.path.exists(target_path):
            # If target does not exist, skip or create parent and touch file
            os.makedirs(os.path.dirname(target_path), exist_ok=True)
            open(target_path, 'a', encoding='utf-8').close()

        with open(target_path, 'r', encoding='utf-8') as tf:
            orig_lines = tf.read().splitlines()

        # Split hunks by @@ markers
        hunks = re.split(r"@@", block)
        new_text = None
        cur_lines = orig_lines
        for hunk in hunks:
            # collect removed and added lines in this hunk
            removed = [line[1:] for line in hunk.splitlines() if line.startswith('-')]
            added = [line[1:] for line in hunk.splitlines() if line.startswith('+')]
            if not removed and not added:
                continue

            # Find the first place where the 'removed' sequence appears in cur_lines
            replaced = False
            for i in range(0, len(cur_lines) - len(removed) + 1):
                if cur_lines[i:i+len(removed)] == removed:
                    cur_lines = cur_lines[:i] + added + cur_lines[i+len(removed):]
                    replaced = True
                    break

            if not replaced:
                # as a fallback, try to match by stripping whitespace
                stripped_removed = [r.strip() for r in removed]
                for i in range(0, len(cur_lines) - len(removed) + 1):
                    if [l.strip() for l in cur_lines[i:i+len(removed)]] == stripped_removed:
                        cur_lines = cur_lines[:i] + added + cur_lines[i+len(removed):]
                        replaced = True
                        break

            if not replaced:
                raise RuntimeError(f"Failed to apply hunk to {rel_path}: removed block not found")

        # Write updated file
        with open(target_path, 'w', encoding='utf-8') as tf:
            tf.write('\n'.join(cur_lines) + '\n')

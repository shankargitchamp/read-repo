# scripts/apply_patch.py
"""Apply unified patch files in demo_repo/prs/*.patch to a temporary copy and return the path.

Usage: python scripts/apply_patch.py demo_repo/prs/pr_12.patch

This script uses 'git apply' to apply patches. Requires git installed.
"""
import sys
import tempfile
import shutil
import os
import subprocess


def apply_patch_to_copy(patch_file: str, src_repo: str = 'demo_repo') -> str:
    tmpdir = tempfile.mkdtemp(prefix='repo_copy_')
    dst = os.path.join(tmpdir, 'repo')
    shutil.copytree(src_repo, dst)
    # apply patch
    try:
        subprocess.run(['git', 'init'], cwd=dst, check=True, stdout=subprocess.DEVNULL)
        subprocess.run(['git', 'add', '.'], cwd=dst, check=True, stdout=subprocess.DEVNULL)
        subprocess.run(['git', 'commit', '-m', 'initial'], cwd=dst, check=True, stdout=subprocess.DEVNULL)
        subprocess.run(['git', 'apply', os.path.abspath(patch_file)], cwd=dst, check=True)
        return dst
    except subprocess.CalledProcessError as e:
        shutil.rmtree(tmpdir, ignore_errors=True)
        raise


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: python scripts/apply_patch.py <patchfile>')
        sys.exit(1)
    repo_path = apply_patch_to_copy(sys.argv[1])
    print('Patched repo created at:', repo_path)

"""Convert project custom patch files (*** Begin Patch / *** Update File) into
standard unified diffs that `git apply` accepts.

Usage: python scripts/convert_patches.py <patchfile> [<patchfile> ...]
If run with no args, it converts all `demo_repo/prs/*.patch` and writes `*.diff`
next to each original patch.
"""
import sys
import os
import re
from typing import List


def parse_custom_patch(patch_text: str):
    """Return list of (rel_path, hunks) where hunks are (removed_lines, added_lines) lists.

    This correctly finds each `*** Update File: <path>` block and its body.
    """
    pattern = re.compile(r"\*\*\*\s+Update File:\s*(.+?)\n(.*?)(?=(\*\*\*\s+Update File:|\Z))", re.DOTALL)
    results = []
    for m in pattern.finditer(patch_text):
        rel_path = m.group(1).strip().replace('\\\r','').strip()
        body = m.group(2)
        hunks = []
        for part in re.split(r"@@", body):
            removed = [line[1:] for line in part.splitlines() if line.startswith('-')]
            added = [line[1:] for line in part.splitlines() if line.startswith('+')]
            if removed or added:
                hunks.append((removed, added))
        results.append((rel_path, hunks))
    return results


def read_file_lines(repo_root: str, rel_path: str) -> List[str]:
    p = os.path.join(repo_root, rel_path)
    if not os.path.exists(p):
        return []
    with open(p, 'r', encoding='utf-8') as f:
        return f.read().splitlines()


def find_block_index(lines: List[str], block: List[str]):
    """Find first index where block occurs exactly in lines, return 0-based index or -1."""
    if not block:
        return 0
    for i in range(0, len(lines) - len(block) + 1):
        if lines[i:i+len(block)] == block:
            return i
    # try stripped match
    stripped = [b.strip() for b in block]
    for i in range(0, len(lines) - len(block) + 1):
        if [l.strip() for l in lines[i:i+len(block)]] == stripped:
            return i
    return -1


def build_unified_diff(repo_root: str, rel_path: str, hunks: List[tuple]):
    """Apply hunks to the original file in memory and produce a real unified diff.

    This uses difflib.unified_diff to compute correct hunk headers so `git apply`
    will accept the resulting patch.
    """
    import difflib

    orig_lines = read_file_lines(repo_root, rel_path)
    cur_lines = orig_lines[:]
    for removed, added in hunks:
        idx = find_block_index(cur_lines, removed)
        if idx == -1:
            # as a fallback, append added lines at end
            idx = len(cur_lines)
        cur_lines = cur_lines[:idx] + added + cur_lines[idx+len(removed):]

    # produce unified diff between orig_lines and cur_lines
    diff_lines = list(difflib.unified_diff(orig_lines, cur_lines, fromfile=f'a/{rel_path}', tofile=f'b/{rel_path}', lineterm=''))
    return '\n'.join(diff_lines) + '\n' if diff_lines else ''


def convert_file(patch_path: str, repo_root: str = 'demo_repo'):
    with open(patch_path, 'r', encoding='utf-8') as f:
        text = f.read()
    items = parse_custom_patch(text)
    if not items:
        print(f"No patchable blocks found in {patch_path}")
        return
    diffs = []
    for rel_path, hunks in items:
        diff_text = build_unified_diff(repo_root, rel_path, hunks)
        diffs.append(diff_text)
    out_path = os.path.splitext(patch_path)[0] + '.diff'
    with open(out_path, 'w', encoding='utf-8') as out:
        out.write('\n'.join(diffs))
    print(f"Wrote unified diff: {out_path}")


def main(argv):
    if len(argv) > 1:
        files = argv[1:]
    else:
        prs_dir = os.path.join('demo_repo', 'prs')
        files = [os.path.join(prs_dir, f) for f in os.listdir(prs_dir) if f.endswith('.patch')]
    for p in files:
        convert_file(p)


if __name__ == '__main__':
    main(sys.argv)

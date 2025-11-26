# tools/diff_tool.py
"""
Utilities to parse unified diffs or extract changed file names from patch text.
"""

import re

def list_files_in_patch(patch_text: str):
    # simple heuristic: look for lines starting with *** Update File: or --- a/filename
    files = set()
    for line in patch_text.splitlines():
        m = re.match(r"^\*\*\* Update File: (.+)$", line)
        if m:
            files.add(m.group(1).strip())
        m2 = re.match(r"^\+\+\+ b/(.+)$", line)
        if m2:
            files.add(m2.group(1).strip())
    return list(files)

# tools/file_indexer.py
"""
Small helper to index files for quick search (filename -> path)
"""

import os

def index_files(root: str):
    idx = {}
    for dirpath, dirnames, filenames in os.walk(root):
        for f in filenames:
            idx.setdefault(f, []).append(os.path.join(dirpath, f))
    return idx

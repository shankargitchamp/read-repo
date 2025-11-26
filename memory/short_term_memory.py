# memory/short_term_memory.py
"""
Short-term in-memory cache for session-lifetime data.
"""

class ShortTermMemory:
    def __init__(self):
        self._store = {}

    def set(self, key, val):
        self._store[key] = val

    def get(self, key, default=None):
        return self._store.get(key, default)

    def clear(self):
        self._store.clear()

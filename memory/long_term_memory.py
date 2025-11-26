# memory/long_term_memory.py
"""
Tiny wrapper around sqlite MemoryBank; you already have services/memory_bank.py,
so this file can import and expose higher-level APIs.
"""

from services.memory_bank import MemoryBank

class LongTermMemory:
    def __init__(self, path="memory.db"):
        self.mb = MemoryBank(path)

    def store_event(self, etype, payload):
        self.mb.write_event(etype, payload)

    def query(self, etype=None, limit=100):
        return self.mb.get_events(etype=etype, limit=limit)

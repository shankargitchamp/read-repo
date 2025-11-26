# tests/test_agents.py
import pytest
from services.memory_bank import MemoryBank

def test_memory_bank_write_read(tmp_path):
    db = tmp_path / "test_mem.db"
    mb = MemoryBank(str(db))
    mb.write_event("test.evt", {"x": 1})
    evs = mb.get_events("test.evt", limit=10)
    assert len(evs) >= 1
    assert evs[0]["type"] == "test.evt"

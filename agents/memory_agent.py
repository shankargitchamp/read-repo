# agents/memory_agent.py
"""
Memory agent — consolidates events into higher-level summaries and performs compaction.
Keeps short-term and long-term summaries in the MemoryBank.
"""

from services.observability import get_logger
from datetime import datetime

logger = get_logger("memory_agent")

class MemoryAgent:
    def __init__(self, broker, memory, config=None):
        self.broker = broker
        self.memory = memory
        self.config = config or {}
        broker.subscribe("repo.snapshot", self.on_snapshot)
        broker.subscribe("governance.decision", self.on_decision)

    async def on_snapshot(self, message):
        summary = {"ts": datetime.utcnow().isoformat(), "type": "snapshot_summary", "data": {"repo": message.get("repo"), "manifests": message.get("manifests", [])}}
        self.memory.write_event("summary.snapshot", summary)

    async def on_decision(self, message):
        # store decisions as part of long-term memory
        self.memory.write_event("summary.decision", {"ts": datetime.utcnow().isoformat(), "decision": message})
        # create a compacted key for reporting
        key = f"last_decision:{message.get('candidate')}"
        self.memory.put_kv(key, message)
        logger.info(f"memory_agent: stored decision for {message.get('candidate')}")

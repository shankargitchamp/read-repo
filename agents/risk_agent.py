# agents/risk_agent.py
"""
Risk agent — additional checks for risky code patterns (eval, shell, network).
This supplements static analysis by scanning diffs or files for dangerous tokens.
"""

import re
from services.observability import get_logger

logger = get_logger("risk_agent")

RISK_PATTERNS = [
    r"\beval\s*\(",
    r"\bos\.system\s*\(",
    r"\bsubprocess\.",
    r"\brequests\.get\s*\(",
    r"\bexec\s*\(",
]

def scan_text_for_risk(text: str):
    hits = []
    for p in RISK_PATTERNS:
        if re.search(p, text):
            hits.append(p)
    return hits

class RiskAgent:
    def __init__(self, broker, memory, config=None):
        self.broker = broker
        self.memory = memory
        self.config = config or {}
        broker.subscribe("pr.candidates", self.on_pr_candidates)

    async def on_pr_candidates(self, message):
        repo = message["repo"]
        for c in message.get("candidates", []):
            diff = c.get("diff", "") or ""
            hits = scan_text_for_risk(diff)
            report = {"candidate_id": c["id"], "risk_patterns": hits}
            self.memory.write_event("pr.risk", {"repo": repo, "report": report})
            await self.broker.publish("pr.risk", {"repo": repo, "report": report})
            logger.info(f"risk_agent: {c['id']} patterns={len(hits)}")

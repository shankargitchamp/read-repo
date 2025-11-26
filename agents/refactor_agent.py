# agents/refactor_agent.py
"""
Refactor agent — lightweight transformer that proposes AST-safe small refactors.
For demo: it will suggest replacing manual loops with comprehensions when safe.
"""

import ast
from services.observability import get_logger

logger = get_logger("refactor_agent")

class RefactorAgent:
    def __init__(self, broker, memory, config=None):
        self.broker = broker
        self.memory = memory
        broker.subscribe("pr.candidates", self.on_prs)

    async def on_prs(self, message):
        repo = message["repo"]
        for c in message.get("candidates", []):
            # in production: apply the diff to temp repo and run AST analysis
            # demo: naive check in diff text for certain patterns
            diff = c.get("diff", "")
            suggestion = None
            if "for " in diff and ".append(" in diff:
                suggestion = "Consider using list comprehension for small loops to improve readability"
            if suggestion:
                self.memory.write_event("pr.refactor", {"repo":repo, "candidate": c["id"], "suggestion": suggestion})
                await self.broker.publish("pr.refactor", {"repo":repo, "candidate": c["id"], "suggestion": suggestion})
                logger.info(f"refactor_agent: suggestion for {c['id']}")

# agents/pr_similarity_agent.py
"""
PR similarity agent: builds basic TF-IDF or embedding-based similarity between PRs and historical fixes.
For demo we use a simple token overlap score.
"""

from collections import Counter
from services.observability import get_logger

logger = get_logger("pr_similarity")

def token_score(a: str, b: str):
    ta = a.split()
    tb = b.split()
    ca = Counter(ta)
    cb = Counter(tb)
    common = sum(min(ca[t], cb[t]) for t in set(ca) & set(cb))
    return common

class PRSimilarityAgent:
    def __init__(self, broker, memory, config=None):
        self.broker = broker
        self.memory = memory
        broker.subscribe("pr.candidates", self.on_candidates)

    async def on_candidates(self, message):
        repo = message["repo"]
        candidates = message.get("candidates", [])
        # naive pairwise similarity
        scored = []
        for i, a in enumerate(candidates):
            best = 0
            for j, b in enumerate(candidates):
                if i == j:
                    continue
                s = token_score(a.get("diff", ""), b.get("diff", ""))
                best = max(best, s)
            scored.append({"candidate": a, "similarity_best": best})
        self.memory.write_event("pr.similarity", {"repo": repo, "data": scored})
        await self.broker.publish("pr.similarity", {"repo": repo, "data": scored})
        logger.info("pr_similarity: published similarity data")

# agents/governance_agent.py
"""
Governance agent: consumes quality/security/test reports and
decides whether to auto-merge, request changes, or require manual review.
"""

from services.observability import get_logger

logger = get_logger("governance")

def compute_risk_score(quality_report: dict = None, security_report: dict = None, test_result: dict = None) -> int:
    score = 100
    # Tests
    if test_result is None or not test_result.get("passed", False):
        score -= 50
    # Security findings penalize heavily
    if security_report:
        # if bandit returned any issues, penalize
        findings = security_report.get("results") or security_report.get("issues") or []
        if findings:
            score -= min(40, 10 + len(findings) * 5)
    # Quality report may provide a score (0-100)
    if quality_report and isinstance(quality_report.get("score"), (int, float)):
        score = min(score, int(quality_report["score"]))
    return max(0, score)

class GovernanceAgent:
    def __init__(self, broker, memory, config=None):
        self.broker = broker
        self.memory = memory
        self.config = config or {}
        broker.subscribe("pr.quality", self.on_quality)
        broker.subscribe("pr.security", self.on_security)
        broker.subscribe("pr.tests", self.on_tests)
        # store interim per-candidate state
        self._cache = {}

    async def on_quality(self, message):
        cid = message["report"].get("candidate_id")
        self._cache.setdefault(cid, {})["quality"] = message["report"]
        await self._try_decide(cid)

    async def on_security(self, message):
        cid = message["report"].get("candidate_id")
        self._cache.setdefault(cid, {})["security"] = message["report"]
        await self._try_decide(cid)

    async def on_tests(self, message):
        cid = message.get("candidate")
        self._cache.setdefault(cid, {})["tests"] = message.get("result")
        await self._try_decide(cid)

    async def _try_decide(self, candidate_id):
        entry = self._cache.get(candidate_id, {})
        # Wait until tests and quality are available; security optional
        if "quality" not in entry or "tests" not in entry:
            return
        quality = entry.get("quality")
        security = entry.get("security")
        tests = entry.get("tests")
        score = compute_risk_score(quality, security, tests)
        decision = "auto_merge" if score >= 90 else ("request_changes" if score >= 50 else "require_manual_review")
        evt = {"candidate": candidate_id, "score": score, "decision": decision, "quality": quality, "security": security, "tests": tests}
        self.memory.write_event("governance.decision", evt)
        await self.broker.publish("governance.decision", evt)
        logger.info(f"governance: candidate={candidate_id} score={score} decision={decision}")

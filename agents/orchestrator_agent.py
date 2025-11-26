# agents/orchestrator_agent.py
import asyncio
from services.a2a_broker import A2ABroker
from services.memory_bank import MemoryBank
from services.session_service import SessionService
from services.observability import setup_logging, get_logger
from agents.repo_scanner_agent import RepoScannerAgent
from agents.issue_triage_agent import IssueTriageAgent
from agents.dependency_agent import DependencyAgent
from agents.pr_recommendation_agent import PRRecommendationAgent
from agents.code_quality_agent import CodeQualityAgent
from agents.test_generation_agent import TestGenerationAgent
from agents.security_scan_agent import SecurityScanAgent
from agents.human_interaction_agent import HumanInteractionAgent

setup_logging()
logger = get_logger('orchestrator')

class Orchestrator:
    def __init__(self, repo_path: str, config: dict = None):
        self.repo = repo_path
        self.config = config or {}
        self.broker = A2ABroker()
        self.memory = MemoryBank(self.config.get('memory_db', 'memory.db'))
        self.sessions = SessionService()
        # instantiate tools & agents
        self.repo_scanner = RepoScannerAgent(self.broker, self.memory, self.config)
        self.issue_triage = IssueTriageAgent(self.broker, self.memory, self.config)
        self.dependency = DependencyAgent(self.broker, self.memory, self.config)
        self.pr_recommender = PRRecommendationAgent(self.broker, self.memory, self.config)
        self.code_quality = CodeQualityAgent(self.broker, self.memory, self.config)
        self.test_gen = TestGenerationAgent(self.broker, self.memory, self.config)
        self.security = SecurityScanAgent(self.broker, self.memory, self.config)
        self.human = HumanInteractionAgent(self.broker, self.memory, self.config)

    async def run_once(self):
        logger.info('orchestrator: starting run')
        await self.repo_scanner.scan(self.repo)
        # allow event loop to process messages
        await asyncio.sleep(1)

    async def run_loop(self, interval_seconds=60):
        try:
            while True:
                await self.run_once()
                await asyncio.sleep(interval_seconds)
        except asyncio.CancelledError:
            logger.info('orchestrator: cancelled')

if __name__ == '__main__':
    import sys
    repo = sys.argv[1] if len(sys.argv) > 1 else 'demo_repo'
    orch = Orchestrator(repo)
    asyncio.run(orch.run_once())

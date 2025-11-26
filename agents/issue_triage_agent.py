# agents/issue_triage_agent.py
from services.observability import get_logger

logger = get_logger('issue_triage')

class IssueTriageAgent:
    def __init__(self, broker, memory, config=None):
        self.broker = broker
        self.memory = memory
        self.config = config or {}
        broker.subscribe('repo.snapshot', self.on_repo_snapshot)

    async def on_repo_snapshot(self, message):
        repo = message['repo']
        # For demo, create mocked issues or call GitHubTool when integrated
        issues = [
            {'id': 101, 'title': 'memory leak in parser', 'body': '...'},
            {'id': 102, 'title': 'docs: example wrong', 'body': '...'},
        ]
        self.memory.write_event('issues.fetched', {'repo': repo, 'issues': issues})
        await self.broker.publish('issues.fetched', {'repo': repo, 'issues': issues})
        logger.info(f'issue_triage: published {len(issues)} issues for {repo}')


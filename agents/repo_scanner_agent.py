# agents/repo_scanner_agent.py
import os
from services.observability import get_logger

logger = get_logger('repo_scanner')

class RepoScannerAgent:
    def __init__(self, broker, memory, config=None):
        self.broker = broker
        self.memory = memory
        self.config = config or {}

    async def scan(self, repo_path: str):
        # Discover manifests and repo structure
        manifests = []
        for root, dirs, files in os.walk(repo_path):
            for f in files:
                if f in ('package.json','pyproject.toml','requirements.txt','setup.py'):
                    manifests.append(os.path.join(root,f))
        snapshot = {'repo': repo_path, 'manifests': manifests}
        self.memory.write_event('repo.snapshot', snapshot)
        await self.broker.publish('repo.snapshot', snapshot)
        logger.info(f'scanned {repo_path} -> {len(manifests)} manifests')

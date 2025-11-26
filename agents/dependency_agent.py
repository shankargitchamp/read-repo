# agents/dependency_agent.py
from services.observability import get_logger
from tools.dependency_tool import DependencyTool

logger = get_logger('dependency_agent')

class DependencyAgent:
    def __init__(self, broker, memory, config=None):
        self.broker = broker
        self.memory = memory
        self.tool = DependencyTool()
        broker.subscribe('repo.snapshot', self.on_snapshot)

    async def on_snapshot(self, message):
        repo = message['repo']
        # scan repo root for known manifests
        deps = self.tool.scan_requirements(repo) + self.tool.scan_package_json(repo)
        self.memory.write_event('deps.scan', {'repo': repo, 'deps': deps})
        await self.broker.publish('deps.scan', {'repo': repo, 'deps': deps})
        logger.info(f'dependency_agent: found {len(deps)} dependencies')

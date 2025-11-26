# agents/test_generation_agent.py
from services.observability import get_logger
from tools.sandbox_runner import run_pytest_in_sandbox
from tools.patch_tool import apply_patch_copy
import os

logger = get_logger('test_generation')


class TestGenerationAgent:
    def __init__(self, broker, memory, config=None):
        self.broker = broker
        self.memory = memory
        broker.subscribe('pr.candidates', self.on_pr)

    async def on_pr(self, message):
        repo = message['repo']
        for c in message.get('candidates', []):
            patched_repo = None
            try:
                patch_file = c.get('patch_file')
                if patch_file and os.path.exists(patch_file):
                    patched_repo = apply_patch_copy(repo, patch_file)
                    res = run_pytest_in_sandbox(patched_repo)
                else:
                    res = run_pytest_in_sandbox(repo)

                self.memory.write_event('pr.tests', {'repo': repo, 'candidate': c['id'], 'result': res})
                await self.broker.publish('pr.tests', {'repo': repo, 'candidate': c['id'], 'result': res})
                logger.info('test_generation: ran sandbox tests')
            finally:
                if patched_repo:
                    try:
                        import shutil
                        parent = os.path.dirname(patched_repo)
                        shutil.rmtree(parent, ignore_errors=True)
                    except Exception:
                        pass

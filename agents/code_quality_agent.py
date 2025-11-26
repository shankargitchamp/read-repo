# agents/code_quality_agent.py
from services.observability import get_logger
from tools.static_analysis_tool import StaticAnalysisTool
from tools.patch_tool import apply_patch_copy
import os

logger = get_logger('code_quality')


class CodeQualityAgent:
    def __init__(self, broker, memory, config=None):
        self.broker = broker
        self.memory = memory
        self.tool = StaticAnalysisTool()
        broker.subscribe('pr.candidates', self.on_pr)

    async def on_pr(self, message):
        repo = message['repo']
        for c in message.get('candidates', []):
            patched_repo = None
            try:
                # If a patch file is provided, apply it to a copy and run analysis on the patched copy
                patch_file = c.get('patch_file')
                if patch_file and os.path.exists(patch_file):
                    patched_repo = apply_patch_copy(repo, patch_file)
                    findings = self.tool.run_bandit(patched_repo)
                else:
                    findings = self.tool.run_bandit(repo)

                report = {'candidate_id': c['id'], 'findings': findings, 'score': 70}
                self.memory.write_event('pr.quality', {'repo': repo, 'report': report})
                await self.broker.publish('pr.quality', {'repo': repo, 'report': report})
                logger.info(f'code_quality: published report for {c["id"]}')
            finally:
                # apply_patch_copy creates a temp copy; try to clean up its parent tempdir if present
                if patched_repo:
                    try:
                        # patched_repo is <tmpdir>/repo — remove the parent tmpdir
                        import shutil
                        parent = os.path.dirname(patched_repo)
                        shutil.rmtree(parent, ignore_errors=True)
                    except Exception:
                        pass

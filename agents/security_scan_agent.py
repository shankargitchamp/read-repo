# agents/security_scan_agent.py
from services.observability import get_logger
from tools.static_analysis_tool import StaticAnalysisTool
from tools.patch_tool import apply_patch_copy
import os

logger = get_logger('security_scan')


class SecurityScanAgent:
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
                patch_file = c.get('patch_file')
                if patch_file and os.path.exists(patch_file):
                    patched_repo = apply_patch_copy(repo, patch_file)
                    findings = self.tool.run_bandit(patched_repo)
                else:
                    findings = self.tool.run_bandit(repo)

                report = {'candidate_id': c['id'], 'security_findings': findings}
                self.memory.write_event('pr.security', {'repo': repo, 'report': report})
                await self.broker.publish('pr.security', {'repo': repo, 'report': report})
                logger.info('security_scan: published security report')
            finally:
                if patched_repo:
                    try:
                        import shutil
                        parent = os.path.dirname(patched_repo)
                        shutil.rmtree(parent, ignore_errors=True)
                    except Exception:
                        pass

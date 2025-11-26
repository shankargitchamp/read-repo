# tools/security_tool.py
from tools.static_analysis_tool import StaticAnalysisTool

class SecurityTool:
    def __init__(self):
        self.static = StaticAnalysisTool()

    def scan_repo(self, repo_path: str):
        # wrap bandit results
        return self.static.run_bandit(repo_path)

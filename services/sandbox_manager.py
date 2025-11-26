# services/sandbox_manager.py
"""
Sandbox manager to coordinate ephemeral containers or directories.
For demo we reuse sandbox_runner.run_pytest_in_sandbox which creates a temp copy.
"""

from tools.sandbox_runner import run_pytest_in_sandbox

class SandboxManager:
    def __init__(self, config=None):
        self.config = config or {}

    def run_tests(self, repo_path: str):
        return run_pytest_in_sandbox(repo_path)

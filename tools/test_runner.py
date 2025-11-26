# tools/test_runner.py
from tools.sandbox_runner import run_pytest_in_sandbox

def run_tests(repo_path: str, timeout: int = 60):
    return run_pytest_in_sandbox(repo_path, timeout=timeout)

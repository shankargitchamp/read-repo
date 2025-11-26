# tools/static_analysis_tool.py
import subprocess
import json
import tempfile
import os

class StaticAnalysisTool:
    def __init__(self):
        pass

    def run_bandit(self, repo_path: str) -> dict:
        try:
            proc = subprocess.run(['bandit', '-r', repo_path, '-f', 'json'], capture_output=True, text=True, timeout=60)
            return json.loads(proc.stdout) if proc.stdout else {'error': proc.stderr}
        except Exception as e:
            return {'error': str(e)}

    def run_flake8(self, repo_path: str) -> dict:
        try:
            proc = subprocess.run(['flake8', '--format=json', repo_path], capture_output=True, text=True, timeout=60)
            return json.loads(proc.stdout) if proc.stdout else {'error': proc.stderr}
        except Exception as e:
            return {'error': str(e)}

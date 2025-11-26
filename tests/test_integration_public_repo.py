import os
import subprocess
import tempfile
import shutil
import pytest

def test_orchestrator_with_public_repo():
    """
    Integration test: Clone a small public repo, run orchestrator, check agent results.
    """
    public_repo_url = "https://github.com/octocat/Hello-World.git"
    temp_dir = tempfile.mkdtemp()
    try:
        repo_path = os.path.join(temp_dir, "repo")
        subprocess.check_call(["git", "clone", public_repo_url, repo_path])
        # Run orchestrator on the cloned repo
        result = subprocess.run([
            "python", "orchestrator.py", "--repo", repo_path, "--output", os.path.join(temp_dir, "results.json")
        ], capture_output=True, text=True)
        assert result.returncode == 0, f"Orchestrator failed: {result.stderr}"
        assert os.path.exists(os.path.join(temp_dir, "results.json")), "Results file not created"
    finally:
        shutil.rmtree(temp_dir)

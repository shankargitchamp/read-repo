# tools/sandbox_runner.py
import tempfile
import shutil
import subprocess
import os

def run_pytest_in_sandbox(repo_path: str, timeout: int = 60) -> dict:
    workdir = tempfile.mkdtemp(prefix='sandbox_')
    try:
        dst = os.path.join(workdir, 'repo')
        shutil.copytree(repo_path, dst, dirs_exist_ok=True)
        # run pytest if present
        proc = subprocess.run(['pytest', '-q', '--maxfail=1'], cwd=dst, capture_output=True, text=True, timeout=timeout)
        return {'passed': proc.returncode == 0, 'stdout': proc.stdout, 'stderr': proc.stderr}
    except Exception as e:
        return {'passed': False, 'error': str(e)}
    finally:
        shutil.rmtree(workdir, ignore_errors=True)

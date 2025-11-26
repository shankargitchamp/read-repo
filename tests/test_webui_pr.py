import json
import os
import types
import tempfile
import pytest

import webui.app as appmod

class DummyResp:
    def __init__(self, status_code, json_data):
        self.status_code = status_code
        self._json = json_data

    import json
    import os
    import json
    import os
    import sys
    import pathlib
    import importlib.util
    import pytest

    # Load webui/app.py as a module directly to avoid package import issues
    repo_root = pathlib.Path(__file__).resolve().parents[1]
    app_path = repo_root / 'webui' / 'app.py'
    spec = importlib.util.spec_from_file_location('webui_app_mod', str(app_path))
    appmod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(appmod)


    class DummyResp:
        def __init__(self, status_code, json_data):
            self.status_code = status_code
            self._json = json_data

        def json(self):
            return self._json


    def test_find_existing_pr_found(monkeypatch):
        # Mock requests.get to return a list with one PR
        def fake_get(url, headers=None, timeout=15):
            return DummyResp(200, [{"number": 123, "html_url": "https://github.com/owner/repo/pull/123", "state": "open"}])

        monkeypatch.setattr(appmod.requests, 'get', fake_get)

        result = appmod.find_existing_pr('owner', 'repo', 'forkowner:main')
        assert result.get('found') is True
        assert result.get('pr_number') == 123
        assert 'pr_url' in result


    def test_create_pr_now_creates_pr_and_writes_state(monkeypatch, tmp_path):
        # Prepare a fake repo_state
        fake_state = {
            "original_repo": "owner/repo",
            "original_url": "https://github.com/owner/repo",
            "is_own_repo": False,
            "fork_owner": "forkowner",
            "fork_repo": "forkowner/repo",
            "fork_url": "https://github.com/forkowner/repo.git",
        }

        # Monkeypatch load_repo_state to return fake_state
        monkeypatch.setattr(appmod, 'load_repo_state', lambda: dict(fake_state))

        # Monkeypatch create_pull_request to return success
        def fake_create_pr(original_owner, original_repo, pr_title, pr_body, branch_name="main"):
            return {"success": True, "pr_number": 555, "pr_url": "https://github.com/owner/repo/pull/555"}

        monkeypatch.setattr(appmod, 'create_pull_request', fake_create_pr)

        # Redirect merge status and repo_state files to tmp_path
        monkeypatch.setattr(appmod, 'MERGE_STATUS_FILE', str(tmp_path / 'merge_status.json'))
        monkeypatch.setattr(appmod, 'REPO_STATE_FILE', str(tmp_path / 'repo_state.json'))

        # Ensure files don't exist yet
        if os.path.exists(appmod.MERGE_STATUS_FILE):
            os.remove(appmod.MERGE_STATUS_FILE)
        if os.path.exists(appmod.REPO_STATE_FILE):
            os.remove(appmod.REPO_STATE_FILE)

        # Call create_pr_now synchronously (no background_tasks)
        response = appmod.create_pr_now(background_tasks=None)

        # After calling, merge status file should exist and indicate success
        assert os.path.exists(appmod.MERGE_STATUS_FILE)
        with open(appmod.MERGE_STATUS_FILE) as f:
            ms = json.load(f)
        assert ms.get('status') == 'success'
        assert 'pr_url' in ms.get('details', {})

        # repo_state file should exist and include the PR
        assert os.path.exists(appmod.REPO_STATE_FILE)
        with open(appmod.REPO_STATE_FILE) as f:
            rs = json.load(f)
        assert 'prs' in rs
        assert rs['prs'][0]['pr_number'] == 555
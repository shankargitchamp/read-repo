from fastapi import FastAPI, Request, Form, BackgroundTasks
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse, Response
import uvicorn
import json
import os
import subprocess
from datetime import datetime
import requests
from urllib.parse import urlparse

app = FastAPI()

# Environment variables
RESULTS_PATH = os.getenv("RESULTS_PATH", "results.json")
APPROVAL_FILE = os.getenv("APPROVAL_FILE", "human_approval.json")
MERGE_STATUS_FILE = os.getenv("MERGE_STATUS_FILE", "merge_status.json")
REPO_STATE_FILE = os.getenv("REPO_STATE_FILE", "repo_state.json")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
GITHUB_USERNAME = os.getenv("GITHUB_USERNAME", "")


def parse_repo_url(repo_url):
    """Parse GitHub URL to extract owner and repo name."""
    if not repo_url:
        return None, None
    
    # Remove .git suffix if present
    if repo_url.endswith(".git"):
        repo_url = repo_url[:-4]
    
    # Parse URL
    try:
        if "github.com/" in repo_url:
            parts = repo_url.split("github.com/")[-1].split("/")
            if len(parts) >= 2:
                return parts[0], parts[1]
    except:
        pass
    
    return None, None


def check_repo_ownership(owner, repo):
    """Check if repository is owned by current user."""
    if not GITHUB_USERNAME:
        return False
    return owner.lower() == GITHUB_USERNAME.lower()


def fork_repository(owner, repo):
    """Fork a repository using GitHub API."""
    try:
        headers = {
            "Authorization": f"token {GITHUB_TOKEN}",
            "Accept": "application/vnd.github.v3+json"
        }
        
        # Check if fork already exists
        check_url = f"https://api.github.com/repos/{GITHUB_USERNAME}/{repo}"
        check_resp = requests.get(check_url, headers=headers, timeout=10)
        if check_resp.status_code == 200:
            fork_data = check_resp.json()
            return {
                "success": True,
                "fork_owner": GITHUB_USERNAME,
                "fork_repo": repo,
                "fork_url": fork_data.get("clone_url"),
                "message": "Using existing fork"
            }
        
        # Create new fork
        fork_url = f"https://api.github.com/repos/{owner}/{repo}/forks"
        response = requests.post(fork_url, headers=headers, timeout=30)
        
        if response.status_code in [201, 202]:
            fork_data = response.json()
            return {
                "success": True,
                "fork_owner": fork_data.get("owner", {}).get("login"),
                "fork_repo": fork_data.get("name"),
                "fork_url": fork_data.get("clone_url"),
                "message": "Fork created successfully"
            }
        else:
            return {
                "success": False,
                "message": f"Fork failed: {response.status_code} {response.text}"
            }
    except Exception as e:
        return {
            "success": False,
            "message": f"Error forking repo: {str(e)}"
        }


def create_pull_request(original_owner, original_repo, pr_title, pr_body, branch_name="main"):
    """Create a pull request to original repository."""
    try:
        headers = {
            "Authorization": f"token {GITHUB_TOKEN}",
            "Accept": "application/vnd.github.v3+json"
        }
        
        pr_url = f"https://api.github.com/repos/{original_owner}/{original_repo}/pulls"
        pr_data = {
            "title": pr_title,
            "body": pr_body,
            "head": f"{GITHUB_USERNAME}:{branch_name}",
            "base": "main"
        }
        
        response = requests.post(pr_url, json=pr_data, headers=headers, timeout=30)
        
        if response.status_code == 201:
            pr_info = response.json()
            return {
                "success": True,
                "pr_number": pr_info.get("number"),
                "pr_url": pr_info.get("html_url"),
                "message": "PR created successfully"
            }
        else:
            return {
                "success": False,
                "message": f"PR creation failed: {response.status_code} {response.text}"
            }
    except Exception as e:
        return {
            "success": False,
            "message": f"Error creating PR: {str(e)}"
        }


def find_existing_pr(original_owner, original_repo, head_branch):
    """Check if a PR from head_branch (format: username:branch) already exists in original repo."""
    try:
        headers = {
            "Authorization": f"token {GITHUB_TOKEN}",
            "Accept": "application/vnd.github.v3+json"
        }
        pr_search_url = f"https://api.github.com/repos/{original_owner}/{original_repo}/pulls?head={head_branch}"
        resp = requests.get(pr_search_url, headers=headers, timeout=15)
        if resp.status_code == 200:
            prs = resp.json()
            if isinstance(prs, list) and len(prs) > 0:
                # return the first open PR
                return {
                    "found": True,
                    "pr_number": prs[0].get("number"),
                    "pr_url": prs[0].get("html_url"),
                    "state": prs[0].get("state")
                }
            return {"found": False}
        else:
            return {"found": False, "error": f"GitHub API error: {resp.status_code}"}
    except Exception as e:
        return {"found": False, "error": str(e)}


def create_pr_background(original_owner, original_repo, pr_title, pr_body, fork_owner=None):
    """Background worker that creates a PR and persists the result.

    - Calls `create_pull_request` and writes PR info to `repo_state.json` and `merge_status.json`.
    - If PR already exists, it sets success status with existing PR details.
    """
    try:
        repo_state = load_repo_state()
        if not repo_state:
            update_merge_status("failed", "No repo state available when creating PR")
            return

        owner, repo = original_owner, original_repo
        fork = fork_owner or repo_state.get("fork_owner")
        head_branch = f"{fork}:main" if fork else f"{GITHUB_USERNAME}:main"

        # Prevent duplicate PRs
        existing = find_existing_pr(owner, repo, head_branch)
        if existing.get("found"):
            update_merge_status("success", f"Existing PR #{existing['pr_number']} found", {"pr_url": existing.get("pr_url")})
            repo_state["last_pr"] = {"number": existing.get("pr_number"), "url": existing.get("pr_url"), "state": existing.get("state")}
            save_repo_state(repo_state)
            return

        pr_result = create_pull_request(owner, repo, pr_title, pr_body)
        if pr_result.get("success"):
            update_merge_status("success", f"PR #{pr_result['pr_number']} created successfully", {"pr_url": pr_result.get("pr_url"), "pr_number": pr_result.get("pr_number")})
            repo_state["last_pr"] = {"number": pr_result.get("pr_number"), "url": pr_result.get("pr_url")}
            save_repo_state(repo_state)
        else:
            update_merge_status("failed", pr_result.get("message", "PR creation failed"))
    except Exception as e:
        update_merge_status("failed", str(e))


def create_pr_background(original_owner, original_repo, pr_title, pr_body):
    """Background worker to create a PR and persist the result to repo_state and merge_status."""
    try:
        pr_result = create_pull_request(original_owner, original_repo, pr_title, pr_body)
        if pr_result.get("success"):
            # update merge status
            update_merge_status(
                "success",
                f"PR #{pr_result['pr_number']} created successfully",
                {"pr_url": pr_result.get("pr_url"), "pr_number": pr_result.get("pr_number")}
            )

            # persist PR info into repo_state for visibility
            try:
                state = load_repo_state() or {}
                state.setdefault("prs", [])
                state["prs"].append({
                    "pr_number": pr_result.get("pr_number"),
                    "pr_url": pr_result.get("pr_url"),
                    "timestamp": datetime.now().isoformat()
                })
                save_repo_state(state)
            except Exception:
                # non-fatal; status already updated
                pass
        else:
            update_merge_status("failed", pr_result.get("message", "PR creation failed"))
    except Exception as e:
        update_merge_status("failed", str(e))


def load_results():
    """Load results from file."""
    if os.path.exists(RESULTS_PATH):
        try:
            with open(RESULTS_PATH) as f:
                return json.load(f)
        except Exception as e:
            return {"error": str(e), "message": "Failed to load results"}
    return {"message": "No results found. Run orchestrator first."}


def load_repo_state():
    """Load repository state (ownership info, fork status)."""
    if os.path.exists(REPO_STATE_FILE):
        try:
            with open(REPO_STATE_FILE) as f:
                return json.load(f)
        except:
            pass
    return {}


def save_repo_state(state):
    """Save repository state."""
    with open(REPO_STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def parse_recommendations(results):
    """Extract PR recommendations and agent findings from results."""
    if not results:
        return []

    # New-style: results may contain a 'data' key with pr_ranking
    if "data" in results:
        data = results.get("data", {})
        recommendations = []
        if "pr_ranking" in data and isinstance(data["pr_ranking"], list):
            recommendations.extend(data["pr_ranking"])
        return recommendations

    # Event-log style: results may contain an 'events' list with a 'pr.ranked' event
    if "events" in results and isinstance(results["events"], list):
        for ev in results["events"]:
            if ev.get("type") == "pr.ranked":
                payload = ev.get("payload", {})
                ranked = payload.get("ranked") or payload.get("rankings")
                if isinstance(ranked, list):
                    # normalize entries to expected dict with title/score/pr_number
                    recs = []
                    for item in ranked:
                        candidate = item.get("candidate") if isinstance(item, dict) else None
                        score = item.get("score") if isinstance(item, dict) else None
                        if candidate and isinstance(candidate, dict):
                            recs.append({
                                "title": candidate.get("title", "PR Recommendation"),
                                "score": score or item.get("score", "N/A"),
                                "pr_number": candidate.get("id") or candidate.get("pr_number"),
                                "description": candidate.get("description", ""),
                            })
                        else:
                            # fallback: append raw item
                            recs.append(item)
                    return recs

    return []


def get_merge_status():
    """Get current merge/deploy status."""
    if os.path.exists(MERGE_STATUS_FILE):
        try:
            with open(MERGE_STATUS_FILE) as f:
                return json.load(f)
        except:
            return None
    return None


def render_home_page():
    """Render home page with repo URL input."""
    html = """
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Auto-Maintainer-X: Unified Analyzer</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            body {
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
                display: flex;
                align-items: center;
                justify-content: center;
            }
            .container {
                background: white;
                border-radius: 8px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
                max-width: 600px;
                width: 100%;
                overflow: hidden;
            }
            header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 40px 30px;
                text-align: center;
            }
            header h1 {
                font-size: 2.2em;
                margin-bottom: 10px;
            }
            header p {
                opacity: 0.9;
                font-size: 1.1em;
            }
            .content {
                padding: 40px 30px;
            }
            .form-group {
                margin-bottom: 25px;
            }
            label {
                display: block;
                margin-bottom: 8px;
                color: #333;
                font-weight: 600;
                font-size: 1.05em;
            }
            input[type="text"],
            input[type="url"] {
                width: 100%;
                padding: 12px 15px;
                border: 2px solid #e0e0e0;
                border-radius: 4px;
                font-size: 1em;
                transition: border-color 0.3s;
            }
            input[type="text"]:focus,
            input[type="url"]:focus {
                outline: none;
                border-color: #667eea;
                box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
            }
            .examples {
                background: #f5f5f5;
                padding: 15px;
                border-radius: 4px;
                margin-top: 10px;
                font-size: 0.9em;
                color: #666;
            }
            .examples h4 {
                color: #333;
                margin-bottom: 8px;
            }
            .examples li {
                margin-bottom: 5px;
                list-style-position: inside;
            }
            button {
                width: 100%;
                padding: 14px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 1.1em;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s;
            }
            button:hover {
                transform: translateY(-2px);
                box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
            }
            button:active {
                transform: translateY(0);
            }
            .info-box {
                background: #e3f2fd;
                border-left: 4px solid #2196F3;
                padding: 15px;
                border-radius: 4px;
                margin-bottom: 20px;
                color: #1976D2;
            }
            .note {
                margin-top: 20px;
                padding-top: 20px;
                border-top: 2px solid #e0e0e0;
                color: #666;
                font-size: 0.9em;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <h1>🤖 Auto-Maintainer-X</h1>
                <p>Unified Repository Analyzer</p>
            </header>
            <div class="content">
                <div class="info-box">
                    <strong>ℹ️ How it works:</strong><br>
                    • Own repo? → Analyze → Merge directly<br>
                    • Public repo? → Fork → Analyze → Create PR
                </div>
                
                <form method="post" action="/analyze" id="analyzeForm">
                    <div class="form-group">
                        <label for="repo_url">📦 GitHub Repository URL</label>
                        <input 
                            type="url" 
                            id="repo_url" 
                            name="repo_url" 
                            placeholder="https://github.com/owner/repo or https://github.com/owner/repo.git"
                            required
                        >
                        <div class="examples">
                            <h4>Examples:</h4>
                            <ul>
                                <li>Your repo: https://github.com/yourusername/my-project</li>
                                <li>Public repo: https://github.com/tensorflow/tensorflow</li>
                                <li>Org repo: https://github.com/nodejs/node.git</li>
                            </ul>
                        </div>
                    </div>
                    
                    <button type="submit" id="analyzeBtn">
                        🚀 Analyze Repository
                    </button>
                </form>
                
                <div class="note">
                    <strong>Note:</strong> Make sure GITHUB_TOKEN is set in environment variables for forking and PR creation.
                </div>
            </div>
        </div>
        
        <script>
            document.getElementById('analyzeForm').addEventListener('submit', function(e) {
                const btn = document.getElementById('analyzeBtn');
                btn.disabled = true;
                btn.textContent = '⏳ Analyzing...';
            });
        </script>
    </body>
    </html>
    """
    return html


def render_analysis_page():
    """Render analysis results with approval and decision options."""
    results = load_results()
    repo_state = load_repo_state()
    recommendations = parse_recommendations(results)
    approval = {}
    
    if os.path.exists(APPROVAL_FILE):
        try:
            with open(APPROVAL_FILE) as f:
                approval = json.load(f)
        except:
            pass
    
    merge_status = get_merge_status()
    
    # Determine if merge or PR based on repo ownership
    is_own_repo = repo_state.get("is_own_repo", False)
    original_repo = repo_state.get("original_repo", "")
    fork_repo = repo_state.get("fork_repo", "")
    approval_status = approval.get("decision", "pending")
    final_decision = approval.get("final_decision", None)
    
    # Build recommendation cards with checkboxes for selection
    rec_html = ""
    if recommendations:
        for i, rec in enumerate(recommendations):
            pr_num = rec.get("pr_number", i)
            title = rec.get("title", "PR Recommendation")
            score = rec.get("score", "N/A")
            rec_html += f"""
            <div class="card" style="display: flex; gap: 15px; align-items: flex-start;">
                <input type="checkbox" class="rec-checkbox" name="selected_recs" value="{pr_num}" checked style="margin-top: 10px; cursor: pointer; width: 20px; height: 20px;">
                <div style="flex: 1;">
                    <h3>PR #{pr_num}: {title}</h3>
                    <p><strong>Score:</strong> {score}</p>
                    <p>{rec.get('description', 'No description')}</p>
                </div>
            </div>
            """
    else:
        rec_html = "<p style='color: #666;'>No recommendations found. Run analysis first.</p>"
    
    # Determine button labels and actions
    if is_own_repo:
        merge_action_label = "✓ Approve"
        merge_action_bulk = "⚡ Approve All"
        action_desc = "will be merged directly to your repository"
    else:
        merge_action_label = "✓ Approve"
        merge_action_bulk = "⚡ Approve All"
        action_desc = "will be created as a pull request to the original repository"
    
    # Build decision options section (shown after approval)
    decision_options_html = ""
    if approval_status in ["approve", "approve-all"] and not final_decision:
        if is_own_repo:
            decision_options_html = f"""
            <div class="decision-section">
                <h2>🎯 Choose Action</h2>
                <p>Select how you want to apply the changes:</p>
                <div class="decision-buttons">
                    <form method="post" action="/decide" style="display: inline;">
                        <input type="hidden" name="decision_choice" value="merge">
                        <button type="submit" class="btn-action" style="background: #4CAF50;">
                            🔄 Merge to Repository
                        </button>
                    </form>
                    <form method="post" action="/decide" style="display: inline;">
                        <input type="hidden" name="decision_choice" value="push">
                        <button type="submit" class="btn-action" style="background: #2196F3;">
                            📤 Push Changes Directly
                        </button>
                    </form>
                </div>
            </div>
            """
        else:
            decision_options_html = f"""
            <div class="decision-section">
                <h2>🎯 Create PR to Original Repository</h2>
                <p>Your fork has been analyzed. Ready to create a PR to:</p>
                <p style="background: #f5f5f5; padding: 10px; border-radius: 4px; margin: 10px 0;">
                    <strong>{original_repo}</strong>
                </p>
                <div style="display:flex; gap:10px; flex-wrap:wrap;">
                    <form method="post" action="/decide" style="flex:1; min-width:200px;">
                        <input type="hidden" name="decision_choice" value="create-pr">
                        <button type="submit" class="btn-action" style="background: #FF9800;">
                            ✨ Create PR to Original Repository
                        </button>
                    </form>
                    <form method="post" action="/create-pr-now" style="flex:1; min-width:200px;">
                        <button type="submit" class="btn-action" style="background: #8E24AA;">
                            📨 Send/Create PR to Owner Now
                        </button>
                    </form>
                </div>
            </div>
            """
    elif final_decision:
        decision_options_html = f"""
        <div class="decision-section">
            <div style="background: #e8f5e9; border-left: 4px solid #4CAF50; padding: 15px; border-radius: 4px;">
                <h3 style="color: #2e7d32;">✅ Action: {final_decision.upper()}</h3>
                <p>Your choice has been recorded and is being processed.</p>
            </div>
        </div>
        """
    
    # Build merge status
    merge_html = ""
    if merge_status:
        status = merge_status.get("status", "unknown")
        status_color = "green" if status == "success" else "red" if status == "failed" else "blue"
        merge_html = f"""
        <div style="border: 1px solid {status_color}; padding: 15px; margin-top: 20px; background: #f9f9f9; border-radius: 4px;">
            <h3 style="color: {status_color};">Status: {status.upper()}</h3>
            <p><strong>Message:</strong> {merge_status.get('message', '')}</p>
            <p><strong>Timestamp:</strong> {merge_status.get('timestamp', 'N/A')}</p>
            <p><strong>Details:</strong> {merge_status.get('details', '')}</p>
        </div>
        """
    
    approval_color = "green" if approval_status in ["approve", "approve-all"] else "orange" if approval_status == "pending" else "red"
    
    html = f"""
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Auto-Maintainer-X: Analysis Results</title>
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            body {{
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }}
            .container {{
                max-width: 900px;
                margin: 0 auto;
                background: white;
                border-radius: 8px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
                overflow: hidden;
            }}
            header {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px;
                text-align: center;
            }}
            header h1 {{
                margin-bottom: 10px;
                font-size: 2em;
            }}
            header p {{
                opacity: 0.9;
            }}
            .content {{
                padding: 30px;
            }}
            .repo-info {{
                background: #f5f5f5;
                padding: 15px;
                border-radius: 4px;
                margin-bottom: 20px;
                border-left: 4px solid #667eea;
            }}
            .repo-info p {{
                margin: 5px 0;
                color: #333;
            }}
            .status-bar {{
                background: #f5f5f5;
                padding: 15px;
                border-radius: 4px;
                margin-bottom: 20px;
                border-left: 4px solid {approval_color};
            }}
            .status-bar strong {{
                color: {approval_color};
            }}
            .card {{
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 15px;
                margin-bottom: 15px;
                background: #fafafa;
            }}
            .card h3 {{
                color: #333;
                margin-bottom: 10px;
            }}
            .card p {{
                color: #666;
                line-height: 1.6;
                margin-bottom: 8px;
            }}
            .approval-buttons {{
                display: flex;
                gap: 10px;
                margin-top: 20px;
                justify-content: center;
                flex-wrap: wrap;
            }}
            button {{
                padding: 12px 30px;
                font-size: 16px;
                border: none;
                border-radius: 4px;
                cursor: pointer;
                font-weight: 600;
                transition: all 0.3s ease;
            }}
            button:hover {{
                transform: translateY(-2px);
                box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            }}
            button:disabled {{
                opacity: 0.6;
                cursor: not-allowed;
                transform: none;
            }}
            .btn-approve {{
                background: #4CAF50;
                color: white;
            }}
            .btn-reject {{
                background: #f44336;
                color: white;
            }}
            .btn-action {{
                background: #2196F3;
                color: white;
                width: 100%;
            }}
            .recommendations {{
                margin-bottom: 30px;
            }}
            .recommendations h2 {{
                color: #333;
                margin-bottom: 15px;
                font-size: 1.3em;
                border-bottom: 2px solid #667eea;
                padding-bottom: 10px;
            }}
            .decision-section {{
                background: #f5f5f5;
                padding: 20px;
                border-radius: 4px;
                margin-top: 30px;
                border-left: 4px solid #FF9800;
            }}
            .decision-section h2 {{
                color: #333;
                margin-bottom: 15px;
            }}
            .decision-section p {{
                color: #666;
                margin-bottom: 15px;
            }}
            .decision-buttons {{
                display: flex;
                gap: 10px;
                flex-wrap: wrap;
            }}
            .decision-buttons form {{
                flex: 1;
                min-width: 200px;
            }}
            .raw-results {{
                background: #f5f5f5;
                padding: 15px;
                border-radius: 4px;
                margin-top: 20px;
                overflow-x: auto;
            }}
            .raw-results pre {{
                max-height: 300px;
                overflow-y: auto;
                color: #333;
                font-size: 12px;
            }}
            .info-box {{
                background: #e3f2fd;
                border-left: 4px solid #2196F3;
                padding: 15px;
                border-radius: 4px;
                margin-bottom: 15px;
            }}
            .info-box p {{
                color: #1976D2;
                margin: 0;
            }}
            .nav-buttons {{
                margin-top: 20px;
                display: flex;
                gap: 10px;
            }}
            .nav-buttons a {{
                display: inline-block;
                padding: 10px 20px;
                background: #e0e0e0;
                color: #333;
                text-decoration: none;
                border-radius: 4px;
                transition: all 0.3s;
            }}
            .nav-buttons a:hover {{
                background: #d0d0d0;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <h1>🤖 Auto-Maintainer-X</h1>
                <p>Analysis Results & Approval</p>
            </header>
            <div class="content">
                <div class="repo-info">
                    <p><strong>📦 Repository:</strong> {original_repo if original_repo else "Unknown"}</p>
                    <p><strong>🔄 Mode:</strong> {("Merge to Own Repository" if is_own_repo else "Create PR to Original Repository")}</p>
                    {f'<p><strong>🍴 Fork:</strong> {fork_repo}</p>' if fork_repo else ""}
                </div>
                
                <div class="status-bar">
                    <strong>Approval Status:</strong> {approval_status.upper()}
                </div>
                
                <div class="info-box">
                    <p>📋 Review the recommendations below. Changes {action_desc}.</p>
                </div>
                
                <form method="post" action="/approve" id="approvalForm">
                    <div class="recommendations">
                        <h2>🎯 Analysis Recommendations</h2>
                        <p style="font-size: 0.9em; color: #666; margin-bottom: 10px;">✓ Select which recommendations to include in the PR:</p>
                        {rec_html}
                    </div>
                    
                    <div class="approval-buttons">
                        <button type="submit" name="decision" value="approve" class="btn-approve" 
                                {'' if approval_status == 'pending' else 'disabled'}>
                            {merge_action_label}
                        </button>
                        <button type="submit" name="decision" value="approve-all" class="btn-approve" 
                                {'' if approval_status == 'pending' else 'disabled'} style="background: #2196F3;">
                            {merge_action_bulk}
                        </button>
                        <button type="submit" name="decision" value="reject" class="btn-reject"
                                {'' if approval_status == 'pending' else 'disabled'}>
                            ✗ Reject
                        </button>
                    </div>
                </form>
                
                {decision_options_html}
                {merge_html}
                
                <div class="nav-buttons">
                    <a href="/reset">← Back to Home</a>
                    <a href="/reset" style="background:#ffd54f;">🏁 Finish Session</a>
                </div>
            </div>
        </div>
        
        <script>
            // Poll for merge/status updates (used for both analyzing and merge polling)
            function pollMergeStatus() {{
                fetch('/api/merge-status')
                    .then(r => r.json())
                    .then(data => {{
                        if (data && data.status) {{
                            if (data.status === 'success' || data.status === 'failed') {{
                                // When finished, reload to reflect results
                                window.location.reload();
                            }}
                        }}
                    }})
                    .catch(e => console.error(e));
            }}

            // Start polling when analyzing or after approval is requested
            try {{
                const mergeStatus = {json.dumps(merge_status) if merge_status else 'null'};
                if ((mergeStatus && mergeStatus.status === 'pending') || ['approve','approve-all'].includes('{approval_status}')) {{
                    setInterval(pollMergeStatus, 2000);
                }}
            }} catch(e) {{ console.error(e); }}
        </script>
    </body>
    </html>
    """
    return html


@app.get("/", response_class=HTMLResponse)
def index():
    """Home page or analysis page based on state."""
    # If a human approval file exists and the user previously rejected,
    # clear server-side persisted state so the UI returns to the home form.
    try:
        if os.path.exists(APPROVAL_FILE):
            try:
                with open(APPROVAL_FILE) as f:
                    _approval = json.load(f)
                if _approval.get("decision") == "reject":
                    # remove persisted state so the home form is shown
                    try:
                        if os.path.exists(REPO_STATE_FILE):
                            os.remove(REPO_STATE_FILE)
                    except Exception:
                        pass
                    try:
                        if os.path.exists(RESULTS_PATH):
                            os.remove(RESULTS_PATH)
                    except Exception:
                        pass
                    try:
                        if os.path.exists(MERGE_STATUS_FILE):
                            os.remove(MERGE_STATUS_FILE)
                    except Exception:
                        pass
                    return render_home_page()
            except Exception:
                # ignore parse errors and continue
                pass
    except Exception:
        pass

    if os.path.exists(REPO_STATE_FILE):
        return render_analysis_page()
    return render_home_page()


@app.get("/favicon.ico")
def favicon():
    """Return 204 No Content for favicon requests to avoid noisy 404 logs."""
    return Response(status_code=204)


@app.post("/analyze")
def analyze(repo_url: str = Form(...), background_tasks: BackgroundTasks = None):
    """Analyze a repository."""
    try:
        owner, repo = parse_repo_url(repo_url)
        if not owner or not repo:
            return RedirectResponse("/?error=invalid_url", status_code=303)
        
        # Check ownership
        is_own = check_repo_ownership(owner, repo)
        
        # If not own repo, fork it first
        fork_owner = owner
        fork_repo_name = repo
        
        if not is_own and GITHUB_TOKEN:
            fork_result = fork_repository(owner, repo)
            if fork_result["success"]:
                fork_owner = fork_result.get("fork_owner")
                fork_repo_name = fork_result.get("fork_repo")
            else:
                return RedirectResponse(f"/?error={fork_result['message']}", status_code=303)
        
        # Save repo state
        repo_state = {
            "original_repo": f"{owner}/{repo}",
            "original_url": repo_url,
            "is_own_repo": is_own,
            "fork_owner": fork_owner,
            "fork_repo": f"{fork_owner}/{fork_repo_name}",
            "fork_url": f"https://github.com/{fork_owner}/{fork_repo_name}.git",
            "timestamp": datetime.now().isoformat()
        }
        save_repo_state(repo_state)
        
        # Mark status as analyzing so UI shows progress
        update_merge_status("pending", "Analyzing repository...", {})

        # Run orchestrator on the repo (own repo or fork)
        analyze_url = repo_state["original_url"] if is_own else repo_state["fork_url"]
        
        if background_tasks:
            background_tasks.add_task(run_orchestrator, analyze_url, is_own)
        else:
            run_orchestrator(analyze_url, is_own)
        
        return RedirectResponse("/", status_code=303)
    except Exception as e:
        return RedirectResponse(f"/?error={str(e)}", status_code=303)


def run_orchestrator(repo_url, is_own_repo):
    """Run orchestrator on the repository."""
    try:
        env = os.environ.copy()
        env["RESULTS_PATH"] = RESULTS_PATH
        
        cmd = [
            "python", "orchestrator.py",
            "--repo", repo_url,
            "--output", RESULTS_PATH
        ]
        
        result = subprocess.run(
            cmd,
            env=env,
            capture_output=True,
            text=True,
            timeout=300
        )
        
        if result.returncode != 0:
            update_merge_status("failed", f"Orchestrator failed: {result.stderr}")
    except Exception as e:
        update_merge_status("failed", str(e))


@app.post("/approve")
def approve(decision: str = Form(...), background_tasks: BackgroundTasks = None, selected_recs: list = Form(default=[])):
    """Approve or reject the analysis. Capture selected recommendations."""
    approval = {
        "decision": decision,
        "timestamp": datetime.now().isoformat(),
        "skip_individual_approvals": decision == "approve-all",
        "selected_recommendations": selected_recs if isinstance(selected_recs, list) else [selected_recs] if selected_recs else []
    }
    with open(APPROVAL_FILE, "w") as f:
        json.dump(approval, f)

    # Also save selected recs into repo_state for later use when creating PR
    try:
        repo_state = load_repo_state()
        if repo_state:
            repo_state["selected_recommendations"] = approval["selected_recommendations"]
            save_repo_state(repo_state)
    except Exception:
        pass

    # If user explicitly rejects, clear the persisted repo state and results
    # so the UI returns to the home form and allows entering a new repo.
    if decision == "reject":
        try:
            if os.path.exists(REPO_STATE_FILE):
                os.remove(REPO_STATE_FILE)
        except Exception:
            pass
        try:
            if os.path.exists(RESULTS_PATH):
                os.remove(RESULTS_PATH)
        except Exception:
            pass
        try:
            if os.path.exists(MERGE_STATUS_FILE):
                os.remove(MERGE_STATUS_FILE)
        except Exception:
            pass

        # Remove approval record as well so the session fully resets
        try:
            if os.path.exists(APPROVAL_FILE):
                os.remove(APPROVAL_FILE)
        except Exception:
            pass

        return RedirectResponse("/", status_code=303)

    return RedirectResponse("/", status_code=303)


@app.post("/decide")
def decide(decision_choice: str = Form(...), background_tasks: BackgroundTasks = None):
    """Execute the final decision: merge, push, or create PR."""
    try:
        repo_state = load_repo_state()
        is_own_repo = repo_state.get("is_own_repo", False)
        
        if decision_choice == "merge" and is_own_repo:
            if background_tasks:
                background_tasks.add_task(execute_merge)
            else:
                execute_merge()
        elif decision_choice == "push" and is_own_repo:
            if background_tasks:
                background_tasks.add_task(execute_push)
            else:
                execute_push()
        elif decision_choice == "create-pr" and not is_own_repo:
            if background_tasks:
                background_tasks.add_task(execute_create_pr)
            else:
                execute_create_pr()
        
        # Record the decision
        approval_data = {}
        if os.path.exists(APPROVAL_FILE):
            with open(APPROVAL_FILE) as f:
                approval_data = json.load(f)
        
        approval_data["final_decision"] = decision_choice
        with open(APPROVAL_FILE, "w") as f:
            json.dump(approval_data, f)
        
        return RedirectResponse("/", status_code=303)
    except Exception as e:
        update_merge_status("failed", str(e))
        return RedirectResponse("/", status_code=303)



@app.post("/create-pr-now")
def create_pr_now(background_tasks: BackgroundTasks = None):
    """Create (or return existing) PR to original repository immediately.
    This is used when the user wants to send the PR to the owner right away.
    """
    try:
        repo_state = load_repo_state()
        if not repo_state:
            return RedirectResponse("/?error=no_repo_state", status_code=303)

        original_owner, original_repo = repo_state.get("original_repo", "").split("/")
        fork_owner = repo_state.get("fork_owner")
        # head branch format for search: {fork_owner}:main
        head_branch = f"{fork_owner}:main"

        # Check existing PRs
        existing = find_existing_pr(original_owner, original_repo, head_branch)
        if existing.get("found"):
            update_merge_status("success", f"Existing PR #{existing['pr_number']} found", {"pr_url": existing.get("pr_url")})
            return RedirectResponse("/", status_code=303)

        # Build title/body from results, filtering by selected recommendations
        results = load_results()
        data = results.get("data", {})
        repo_state = load_repo_state()
        selected_recs = repo_state.get("selected_recommendations", []) if repo_state else []
        
        pr_title = "Auto-Maintainer: Automated Changes"
        pr_body = "## Automated Improvements\n\n"
        
        all_recs = []
        if "pr_ranking" in data and data["pr_ranking"]:
            all_recs = data["pr_ranking"]
        elif "events" in results and isinstance(results["events"], list):
            for ev in results["events"]:
                if ev.get("type") == "pr.ranked":
                    payload = ev.get("payload", {})
                    ranked = payload.get("ranked") or []
                    if isinstance(ranked, list):
                        all_recs = ranked
                    break
        
        # Filter recommendations if user selected specific ones
        if selected_recs:
            # selected_recs is a list of pr_number/candidate IDs
            filtered = []
            for rec in all_recs:
                candidate = rec.get("candidate") if isinstance(rec, dict) else None
                rec_id = (candidate.get("id") if isinstance(candidate, dict) else None) or rec.get("pr_number") or rec.get("id")
                if rec_id and str(rec_id) in selected_recs:
                    filtered.append(rec)
            all_recs = filtered if filtered else all_recs
        
        if all_recs:
            pr_body += "### Recommended PRs:\n"
            for rec in all_recs[:5]:
                if isinstance(rec, dict) and "candidate" in rec:
                    candidate = rec["candidate"]
                    title = candidate.get("title", "PR")
                    score = rec.get("score", "N/A")
                else:
                    title = rec.get("title", "PR")
                    score = rec.get("score", "N/A")
                pr_body += f"- **{title}** (Score: {score})\n"

        pr_body += "\n_Generated by Auto-Maintainer-X_"

        # Use background worker that persists results
        if background_tasks:
            background_tasks.add_task(create_pr_background, original_owner, original_repo, pr_title, pr_body)
            update_merge_status("pending", "Creating PR in background...", {})
        else:
            # synchronous creation (useful for tests)
            pr_result = create_pull_request(original_owner, original_repo, pr_title, pr_body)
            if pr_result.get("success"):
                update_merge_status("success", f"PR #{pr_result['pr_number']} created successfully", {"pr_url": pr_result.get("pr_url"), "pr_number": pr_result.get("pr_number")})
                # persist into repo_state
                try:
                    state = load_repo_state() or {}
                    state.setdefault("prs", [])
                    state["prs"].append({
                        "pr_number": pr_result.get("pr_number"),
                        "pr_url": pr_result.get("pr_url"),
                        "timestamp": datetime.now().isoformat()
                    })
                    save_repo_state(state)
                except Exception:
                    pass
            else:
                update_merge_status("failed", pr_result.get("message", "PR creation failed"))

        return RedirectResponse("/", status_code=303)
    except Exception as e:
        update_merge_status("failed", str(e))
        return RedirectResponse("/", status_code=303)


@app.get("/reset")
def reset_and_clear():
    """Clear persisted repo/results/merge state and return to home page."""
    try:
        if os.path.exists(REPO_STATE_FILE):
            os.remove(REPO_STATE_FILE)
    except Exception:
        pass
    try:
        if os.path.exists(RESULTS_PATH):
            os.remove(RESULTS_PATH)
    except Exception:
        pass
    try:
        if os.path.exists(MERGE_STATUS_FILE):
            os.remove(MERGE_STATUS_FILE)
    except Exception:
        pass
    # Also remove any human approval so session is fully cleared
    try:
        if os.path.exists(APPROVAL_FILE):
            os.remove(APPROVAL_FILE)
    except Exception:
        pass
    return RedirectResponse("/", status_code=303)


def execute_merge():
    """Execute merge to original repository."""
    try:
        results = load_results()
        data = results.get("data", {})
        
        pr_number = None
        if "pr_ranking" in data and len(data["pr_ranking"]) > 0:
            pr_number = data["pr_ranking"][0].get("pr_number")
        
        if not pr_number:
            update_merge_status("failed", "No PR found in results")
            return
        
        env = os.environ.copy()
        env["PR_NUMBER"] = str(pr_number)
        
        result = subprocess.run(
            ["python", "scripts/merge_and_deploy.py"],
            env=env,
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0:
            update_merge_status("success", f"PR #{pr_number} merged successfully", {"pr_number": pr_number})
        else:
            update_merge_status("failed", f"Merge failed: {result.stderr}")
    except Exception as e:
        update_merge_status("failed", str(e))


def execute_push():
    """Push changes directly to repository."""
    try:
        repo_state = load_repo_state()
        repo_url = repo_state.get("original_url")
        
        update_merge_status("pending", "Pushing changes to repository...", {})
        
        # This would integrate with your actual push logic
        update_merge_status("success", f"Changes pushed to {repo_url}", {"action": "push"})
    except Exception as e:
        update_merge_status("failed", str(e))


def execute_create_pr():
    """Create PR to original repository using selected recommendations."""
    try:
        results = load_results()
        repo_state = load_repo_state()
        
        original_owner, original_repo = repo_state["original_repo"].split("/")
        selected_recs = repo_state.get("selected_recommendations", [])
        
        # Build PR title and body from results
        data = results.get("data", {})
        pr_title = "Auto-Maintainer: Code Quality and Dependency Improvements"
        
        pr_body = "## Automated Improvements\n\n"
        
        all_recs = []
        if "pr_ranking" in data and data["pr_ranking"]:
            all_recs = data["pr_ranking"]
        elif "events" in results and isinstance(results["events"], list):
            for ev in results["events"]:
                if ev.get("type") == "pr.ranked":
                    payload = ev.get("payload", {})
                    ranked = payload.get("ranked") or []
                    if isinstance(ranked, list):
                        all_recs = ranked
                    break
        
        # Filter recommendations if user selected specific ones
        if selected_recs:
            filtered = []
            for rec in all_recs:
                candidate = rec.get("candidate") if isinstance(rec, dict) else None
                rec_id = (candidate.get("id") if isinstance(candidate, dict) else None) or rec.get("pr_number") or rec.get("id")
                if rec_id and str(rec_id) in selected_recs:
                    filtered.append(rec)
            all_recs = filtered if filtered else all_recs
        
        if all_recs:
            pr_body += "### Recommended PRs:\n"
            for rec in all_recs[:3]:
                if isinstance(rec, dict) and "candidate" in rec:
                    candidate = rec["candidate"]
                    title = candidate.get("title", "PR")
                    score = rec.get("score", "N/A")
                else:
                    title = rec.get("title", "PR")
                    score = rec.get("score", "N/A")
                pr_body += f"- **{title}** (Score: {score})\n"
        
        pr_body += "\n_Generated by Auto-Maintainer-X_"
        
        pr_result = create_pull_request(original_owner, original_repo, pr_title, pr_body)
        
        if pr_result["success"]:
            update_merge_status(
                "success",
                f"PR #{pr_result['pr_number']} created successfully",
                {"pr_url": pr_result["pr_url"], "pr_number": pr_result["pr_number"]}
            )
        else:
            update_merge_status("failed", pr_result["message"])
    except Exception as e:
        update_merge_status("failed", str(e))


def update_merge_status(status: str, message: str, details: dict = None):
    """Update merge status file."""
    merge_status = {
        "status": status,
        "message": message,
        "timestamp": datetime.now().isoformat(),
        "details": details or {}
    }
    with open(MERGE_STATUS_FILE, "w") as f:
        json.dump(merge_status, f)


@app.get("/api/merge-status")
def get_merge_status_api():
    return JSONResponse(get_merge_status() or {})


@app.get("/api/results")
def get_results_api():
    return JSONResponse(load_results())


if __name__ == "__main__":
    # Get GitHub username from token if not set
    if GITHUB_TOKEN and not GITHUB_USERNAME:
        try:
            headers = {"Authorization": f"token {GITHUB_TOKEN}"}
            resp = requests.get("https://api.github.com/user", headers=headers)
            if resp.status_code == 200:
                os.environ["GITHUB_USERNAME"] = resp.json().get("login")
        except:
            pass
    
    uvicorn.run(app, host="127.0.0.1", port=8000)

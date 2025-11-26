# Unified Workflow: Smart Repository Analyzer

## 🎯 Overview

The `feature/github-integration` branch now features a **unified, intelligent workflow**:

### How It Works:
1. **Enter any GitHub repo URL** (web UI input form)
2. **System detects ownership:**
   - ✅ Your repo? → Analyze → Merge directly OR Push code
   - 🍴 Public repo? → Fork → Analyze → Create PR to original OR Push to fork
3. **Review findings on webpage**
4. **One-click approval button** (skip individual checks)
5. **Choose final action:**
   - For your repos: Merge to repo OR Push changes directly
   - For public repos: Create PR to original repository OR Push to your fork

---

## 🚀 Quick Start (5 minutes)

### Prerequisites
```bash
# Set GitHub token (required for forking/PR creation)
set GITHUB_TOKEN=ghp_your_personal_access_token

# Optional: Set GitHub username (auto-detected from token)
set GITHUB_USERNAME=yourusername
```

**Get GitHub Token:**
1. Go to https://github.com/settings/tokens/new
2. Create "Personal access token"
3. Select scopes: `repo`, `public_repo`
4. Copy token and set environment variable

### Run the System

**Terminal 1: Start Web UI**
```bash
cd "D:\Projects\Repo2\Main Project\auto-maintainer-x"
python webui/app.py
```
✅ Opens on `http://localhost:8000`

**Browser:**
```
1. Paste GitHub repo URL:
   - Your repo:   https://github.com/yourusername/my-project
   - Public repo: https://github.com/tensorflow/tensorflow

2. Click "🚀 Analyze Repository"

3. Wait for analysis to complete (1-5 minutes depending on repo size)

4. Review recommendations on webpage

5. Click "⚡ Approve All & [Merge/Create PR]"

6. Choose action:
   - Own repo? → "🔄 Merge to Repository" OR "📤 Push Changes Directly"
   - Public repo? → "✨ Create PR to Original Repository"

7. Watch status update in real-time
```

---

## 📋 Workflow Scenarios

### Scenario 1: Analyze Your Own Repository

```
User Input: https://github.com/yourusername/my-project

System Flow:
┌─────────────────────┐
│ Check Repo Ownership │  ← Is this your repo?
└──────────┬──────────┘
           │ YES
           ↓
┌─────────────────────┐
│   Analyze Directly  │  ← Run orchestrator on original repo
└──────────┬──────────┘
           ↓
┌─────────────────────────────────────────┐
│ Show Results + Approval Buttons          │
│ ⚡ Approve All & Create PR              │
└──────────┬──────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│ User Chooses Action (after approval):    │
│ (1) 🔄 Merge to Repository              │
│ (2) 📤 Push Changes Directly            │
│ (3) Cancel                              │
└──────────┬──────────────────────────────┘
           ↓
┌─────────────────────┐
│ Execute & Report    │
└─────────────────────┘

Results:
✅ Changes merged/pushed to your repository
✅ Status shown on webpage in real-time
✅ User can see success/failure message
```

### Scenario 2: Contribute to a Public Repository

```
User Input: https://github.com/tensorflow/tensorflow

System Flow:
┌─────────────────────┐
│ Check Repo Ownership │  ← Not your repo
└──────────┬──────────┘
           │ NO
           ↓
┌─────────────────────┐
│   Fork Repository   │  ← Creates fork in your account (if not exists)
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│   Analyze Fork      │  ← Run orchestrator on your fork
└──────────┬──────────┘
           ↓
┌─────────────────────────────────────────┐
│ Show Results + Approval Buttons          │
│ ⚡ Approve All & Create PR              │
└──────────┬──────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│ User Chooses Action (after approval):    │
│ ✨ Create PR to Original Repository     │
│ (or Push changes to your fork first)     │
└──────────┬──────────────────────────────┘
           ↓
┌──────────────────────────────────────────┐
│ Create Pull Request to Original Repo     │
│ (using GitHub API)                       │
└──────────┬───────────────────────────────┘
           ↓
┌─────────────────────┐
│ Report PR Link      │
└─────────────────────┘

Results:
✅ PR created in tensorflow/tensorflow repository
✅ Link shown on webpage
✅ User can click to view PR
✅ PR reviewers can merge when ready
```

---

## 🎛️ Approval Options

### Page 1: Home (Repo Input)
```
┌───────────────────────────────────┐
│         Home Page                 │
├───────────────────────────────────┤
│ 📦 GitHub Repository URL          │
│ [Input text field]                │
│                                   │
│ Examples:                         │
│ • Your repo: .../yourusername/... │
│ • Public: .../tensorflow/...      │
│                                   │
│ [🚀 Analyze Repository Button]    │
└───────────────────────────────────┘
```

### Page 2: Analysis Results
```
┌────────────────────────────────────────┐
│        Analysis Results Page            │
├────────────────────────────────────────┤
│ Repository: owner/repo                 │
│ Mode: [Merge to Own / Create PR]       │
│                                        │
│ Approval Status: PENDING               │
│                                        │
│ [PR Recommendation Cards]              │
│                                        │
│ Buttons (if pending):                  │
│ [✓ Approve & Merge/PR]                 │
│ [⚡ Approve All & Merge/PR]            │
│ [✗ Reject]                             │
│                                        │
│ After Approval → Show Decision Section:│
│                                        │
│ For Own Repo:                          │
│ [🔄 Merge]  [📤 Push]                  │
│                                        │
│ For Public Repo:                       │
│ [✨ Create PR to Original]             │
└────────────────────────────────────────┘
```

---

## 📁 Key Files & Their Roles

| File | Purpose |
|------|---------|
| **webui/app.py** | Web UI server (FastAPI); home page + analysis page + approval logic |
| **repo_state.json** | Tracks repo ownership, fork info, analysis URLs (created at runtime) |
| **results.json** | Analysis findings from orchestrator |
| **human_approval.json** | User's approval decision + final choice (merge/push/PR) |
| **merge_status.json** | Real-time status of merge/push/PR operations |

### File Flow
```
User Input (web form)
         ↓
         ├→ repo_state.json (stores owner, fork, URL, is_own_repo)
         ├→ orchestrator.py (analyzes repo/fork)
         │   ↓
         │   results.json (agent findings)
         │
         ├→ human_approval.json (stores user approval + final decision)
         │
         └→ scripts/merge_and_deploy.py OR fork_pr_tool.py
             ↓
             merge_status.json (success/failure/details)
             ↓
             web UI polls /api/merge-status for real-time updates
```

---

## 🔧 Environment Variables

| Variable | Example | Purpose |
|----------|---------|---------|
| `GITHUB_TOKEN` | `ghp_xxx...` | **Required** for fork/PR creation |
| `GITHUB_USERNAME` | `yourusername` | **Optional** (auto-detected from token) |
| `RESULTS_PATH` | `results.json` | Where orchestrator saves findings |
| `APPROVAL_FILE` | `human_approval.json` | Where user decisions are saved |
| `MERGE_STATUS_FILE` | `merge_status.json` | Real-time operation status |
| `REPO_STATE_FILE` | `repo_state.json` | Repo ownership and fork info |

### Set Environment Variables

**Windows CMD:**
```cmd
set GITHUB_TOKEN=ghp_your_token
set GITHUB_USERNAME=yourusername
python webui/app.py
```

**Windows PowerShell:**
```powershell
$env:GITHUB_TOKEN = "ghp_your_token"
$env:GITHUB_USERNAME = "yourusername"
python webui/app.py
```

---

## 🎨 User Interface Features

### Home Page
- Clean, centered input form
- Real examples for reference
- Info box explaining the workflow
- "Analyze Repository" button with loading state

### Analysis Page
- Shows repository info (original + fork if applicable)
- Displays approval status badge
- Shows all PR recommendations as cards
- **Three approval buttons:**
  - ✓ Approve & Merge/PR (individual review mode)
  - ⚡ Approve All & Merge/PR (bulk approval mode)
  - ✗ Reject (stop process)

### Decision Page (Post-Approval)
- Shows available actions based on repo type:
  - **Own repo:** Merge OR Push directly
  - **Public repo:** Create PR to original
- Real-time polling for operation status
- Success/failure message with details

### Real-Time Updates
- JavaScript polls `/api/merge-status` every 2 seconds
- Page auto-updates with operation progress
- Color-coded status (green=success, red=failed, blue=pending)

---

## 💡 Smart Features

### 1. Automatic Ownership Detection
```python
if repo_owner == GITHUB_USERNAME:
    # Your repo → Analyze directly
    mode = "merge"
else:
    # Public repo → Fork then analyze
    fork_and_analyze()
    mode = "create_pr"
```

### 2. Fork Caching
- If you've already forked a repo, system reuses the fork
- No duplicate forks created
- Saves time on subsequent analyses

### 3. Unified Approval Flow
- Single "Approve All" button skips individual checks
- Works for both merge and PR workflows
- Same UX regardless of repo type

### 4. Flexible Final Actions
- **Own repo:** Choose merge OR push after approval
- **Public repo:** Create PR OR push to fork first
- Both options shown on web UI

### 5. Real-Time Status Updates
- JavaScript polling shows live operation status
- No page refresh needed
- Status persisted in merge_status.json

---

## 🔐 Security Considerations

### Token Scope
Your GitHub token should have:
- ✅ `repo` — Full control of repositories
- ✅ `public_repo` — Access to public repositories

### Recommended Scopes
```
repo
public_repo
workflow (optional, if using GitHub Actions)
```

### Best Practices
1. **Never commit tokens to Git** (use .gitignore)
2. **Use environment variables** only
3. **Rotate tokens** periodically
4. **Use fine-grained tokens** if available (GitHub Enterprise)
5. **Limit fork/PR creation** to known repositories

---

## 📊 Approval Decision Matrix

| User Input | Is Own Repo? | System Action | Button Text | Final Options |
|----------|------------|---------------|------------|---------------|
| URL | ✅ YES | Analyze directly | "Approve & Merge" | Merge / Push |
| URL | ❌ NO | Fork → Analyze | "Approve & Create PR" | Create PR / Push |

---

## 🧪 Testing the Unified Workflow

### Test 1: Own Repository
```bash
# Terminal 1
set GITHUB_TOKEN=ghp_xxx
set GITHUB_USERNAME=yourusername
python webui/app.py

# Browser: http://localhost:8000
# Paste: https://github.com/yourusername/my-test-repo
# Click: "🚀 Analyze Repository"
# Wait → Review → Click: "⚡ Approve All & Merge"
# Choose: "🔄 Merge to Repository"
# ✅ Check: PR merged or changes pushed
```

### Test 2: Public Repository
```bash
# Same web UI from above
# Paste: https://github.com/octocat/Hello-World
# Click: "🚀 Analyze Repository"
# System forks automatically
# Wait → Review → Click: "⚡ Approve All & Create PR"
# System creates PR to https://github.com/octocat/Hello-World
# ✅ Check: PR created and visible on original repository
```

### Test 3: Error Handling
```bash
# Try invalid URL: "https://invalid-site.com"
# Expected: Error message on page
# Try without GITHUB_TOKEN (for public repo)
# Expected: Fork fails gracefully, shows error
# Try with wrong token
# Expected: API error message displayed
```

---

## 🆘 Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| "Invalid URL" on submission | Malformed GitHub URL | Use format: `https://github.com/owner/repo` |
| "Fork failed" | Token doesn't have repo scope | Add `repo` scope to token, regenerate |
| "No recommendations" | Orchestrator didn't run | Check Terminal 1 logs, wait longer |
| "Approval buttons disabled" | Already made decision | Delete `human_approval.json` and reload |
| "Merge/PR failed" | Invalid PR number or branch | Check orchestrator output, verify repo state |
| "Can't see status updates" | JavaScript not running | Open browser DevTools, check console |
| "Stuck on 'Analyzing'" | Orchestrator timeout | Large repos take 5+ minutes; check Terminal 1 |

---

## 📚 Related Files

- **QUICKSTART.md** — Quick setup guide
- **BRANCH_WORKFLOWS.md** — Detailed branch comparison
- **QUICK_REFERENCE.md** — Command cheat sheet
- **orchestrator.py** — Main analysis engine
- **scripts/merge_and_deploy.py** — Merge logic
- **tools/fork_pr_tool.py** — Fork/PR helper (if needed)

---

## 🎓 Next Steps

1. **Test with your own repo first** (lower risk)
2. **Then test with a public repo** (fork + PR)
3. **Integrate with GitHub Actions** (CI/CD)
4. **Add webhook notifications** (Slack, email)
5. **Deploy to production** (Docker, K8s)

---

**Status:** ✅ Ready to Use  
**Branch:** `feature/github-integration`  
**Last Updated:** 2025-11-18

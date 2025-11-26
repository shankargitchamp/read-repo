# Quick Reference: Auto-Maintainer-X Unified Workflow

## 📋 TL;DR (Too Long; Didn't Read)

### 🎯 Start Here (Unified Workflow - Recommended)
```bash
cd "D:\Projects\Repo2\Main Project\auto-maintainer-x"
git checkout feature/github-integration

# Set GitHub token
set GITHUB_TOKEN=ghp_your_personal_access_token

# Start web UI (one terminal only!)
python webui/app.py

# Browser: http://localhost:8000
```

### How It Works:
```
1. Paste any GitHub URL (yours or public)
2. Click: "🚀 Analyze Repository"
3. Review recommendations (1-5 minutes)
4. Click: "⚡ Approve All & Merge/PR"
5. Choose final action:
   ✅ Your repo? → Merge OR Push changes
   ✅ Public repo? → Create PR OR Push to fork
```

---

## 🌳 Two Branches Available

### ✅ Branch 1: `feature/github-integration` (UNIFIED)
| Aspect | Details |
|--------|---------|
| **Web UI** | Single input form for ANY repo |
| **Ownership detection** | Auto-detects if repo is yours |
| **Your repo** | Analyze → Choose: Merge or Push |
| **Public repo** | Auto-fork → Analyze → Choose: PR or Push |
| **Approval** | Single "Approve All" button |
| **Real-time** | Live status updates |
| **Files** | `webui/app.py` only |
| **🏆 Recommended?** | **YES - Use this** |

### 🔵 Branch 2: `feature/fork-and-pr` (FORK-ONLY)
| Aspect | Details |
|--------|---------|
| **Web UI** | Input form for public repos only |
| **Workflow** | Fork → Analyze → Create PR |
| **Best for** | Contributing to open source |
| **Files** | `webui/app_fork_pr.py` + helper tools |
| **When to use** | Prefer simpler, single-purpose UI |

---

## 🚀 Quick Start (5 minutes)

### Setup (One-time)
```bash
# 1. Get GitHub token
#    Visit: https://github.com/settings/tokens/new
#    Scopes: repo, public_repo
#    Copy token

# 2. Switch to unified branch
git checkout feature/github-integration

# 3. Set environment variables
set GITHUB_TOKEN=ghp_your_token
set GITHUB_USERNAME=yourusername
```

### Run
```bash
# One terminal only
python webui/app.py

# Open: http://localhost:8000
# Done!
```

### Use
```
1. Paste GitHub URL (any repo)
2. Click "🚀 Analyze Repository"
3. Review + Approve → Choose action
4. Watch status update in real-time
```

---

## 🎯 Which Branch?

**Use Branch 1 (Unified) if:**
- ✅ You want ONE solution for everything
- ✅ You need to analyze your own repos
- ✅ You want to contribute to open source (auto-fork + PR)
- ✅ You like modern, intuitive UI
- ✅ You want real-time status updates

**Use Branch 2 (Fork-only) if:**
- ✅ You ONLY analyze public repos
- ✅ You prefer simpler UI
- ✅ You don't care about analyzing your own repos

**→ Most users should use Branch 1**

---

## 📁 File Structure

### Branch 1: `feature/github-integration` (Unified)
```
auto-maintainer-x/
├── webui/
│   ├── app.py                 ← Main web UI (unified)
│   └── app_unified.py         ← Backup copy
├── orchestrator.py            ← Analysis engine
├── scripts/
│   └── merge_and_deploy.py    ← Merge logic
├── UNIFIED_WORKFLOW.md        ← Detailed guide
├── QUICKSTART.md              ← Setup guide
└── repo_state.json            ← Runtime state (auto-created)
```

### Branch 2: `feature/fork-and-pr` (Fork-only)
```
auto-maintainer-x/
├── webui/
│   ├── app.py
│   └── app_fork_pr.py         ← Fork-only web UI
├── tools/
│   └── fork_pr_tool.py        ← Fork/PR helpers
└── QUICKSTART_FORK_PR.md
```

---

## 💡 Workflow Examples

### Example 1: Improve Your Project
```bash
1. URL: https://github.com/yourusername/my-project
2. System: Analyzes directly (no fork needed)
3. Options after approval:
   - 🔄 Merge to Repository
   - 📤 Push Changes Directly
```

### Example 2: Contribute to TensorFlow
```bash
1. URL: https://github.com/tensorflow/tensorflow
2. System: Auto-forks to your account
3. System: Analyzes your fork
4. Options after approval:
   - ✨ Create PR to tensorflow/tensorflow
   - 📤 Push to your fork first
```

### Example 3: Just Check Quality (No Changes)
```bash
1. URL: https://github.com/any-owner/any-repo
2. Review findings
3. Click: ✗ Reject
   (No changes made, just read-only analysis)
```

---

## 🔑 Environment Variables

| Variable | Example | Required? | Purpose |
|----------|---------|-----------|---------|
| `GITHUB_TOKEN` | `ghp_xxx...` | ✅ YES | Fork/PR creation |
| `GITHUB_USERNAME` | `yourusername` | ⚠️ Optional | Auto-detected from token |
| `RESULTS_PATH` | `results.json` | ⚠️ Optional | Analysis results location |
| `APPROVAL_FILE` | `human_approval.json` | ⚠️ Optional | User decisions |
| `MERGE_STATUS_FILE` | `merge_status.json` | ⚠️ Optional | Operation status |
| `REPO_STATE_FILE` | `repo_state.json` | ⚠️ Optional | Repo ownership info |

### Set Variables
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

## 🎨 Web UI Pages

### Home Page
- Text input: "Paste GitHub repo URL"
- Examples: own repo, public repo, org repo
- Button: "🚀 Analyze Repository"
- Info box: Explains auto-fork and auto-detect

### Analysis Page
- Repository info (original + fork if applicable)
- Approval status badge
- PR recommendations (cards)
- Buttons: Approve / Approve All / Reject
- Decision buttons (after approval):
  - Own repo: Merge OR Push
  - Public repo: Create PR OR Push to fork
- Real-time status updates

### Status
- Color-coded: green (success), red (failed), blue (pending)
- Updates every 2 seconds
- Shows message and details
- Auto-refresh on success

---

## 🧪 Testing

### Test Own Repository
```bash
python webui/app.py

# Browser:
# URL: https://github.com/yourusername/test-repo
# Click: "🚀 Analyze Repository"
# Wait → Review → "⚡ Approve All & Merge"
# Choose: "🔄 Merge to Repository"
# ✅ Check: Merged to your repo
```

### Test Public Repository
```bash
python webui/app.py

# Browser:
# URL: https://github.com/octocat/Hello-World
# Click: "🚀 Analyze Repository"
# Wait → Review → "⚡ Approve All & Create PR"
# Choose: "✨ Create PR to Original Repository"
# ✅ Check: PR created in octocat/Hello-World
```

### Test Rejection
```bash
python webui/app.py

# Browser:
# URL: https://github.com/any-owner/any-repo
# Click: "🚀 Analyze Repository"
# Wait → Review → "✗ Reject"
# ✅ Check: No changes made (read-only analysis)
```

---

## 🆘 Troubleshooting

| Problem | Cause | Fix |
|---------|-------|-----|
| "Invalid URL" | Bad format | Use: `https://github.com/owner/repo` |
| "Fork failed" | Token scope issue | Add `repo` scope to token at https://github.com/settings/tokens |
| "Connection refused" | Port already in use | Kill other processes on 8000, or use `python webui/app.py --port 8001` |
| "No recommendations" | Orchestrator still running | Wait 1-5 minutes (depends on repo size) |
| "Buttons disabled" | Already made decision | Delete `human_approval.json`, reload |
| "Status stuck on pending" | JS issue | Open DevTools (F12), check console |
| "Can't approve after rejection" | Expected behavior | Delete `human_approval.json` to reset |
| "Orchestrator timeout" | Very large repo | Expect up to 10 minutes for massive repos |

---

## 📚 Documentation

| File | Purpose |
|------|---------|
| **UNIFIED_WORKFLOW.md** | Detailed guide (all features explained) |
| **QUICKSTART.md** | Setup & first run |
| **BRANCH_WORKFLOWS.md** | Technical branch comparison |
| **QUICK_REFERENCE.md** | This file (cheat sheet) |

---

## 📞 Common Commands

```bash
# Clone repo
git clone https://github.com/surajg-05/AUTO-MAINTAINER-X.git

# Switch to unified branch
git checkout feature/github-integration

# See current branch
git branch --show-current

# See all branches
git branch -a

# Pull latest changes
git pull origin feature/github-integration

# View recent commits
git log --oneline -10

# Check status
git status
```

---

## ⚡ Pro Tips

1. **Large repos?** Analysis takes 5+ minutes (TensorFlow: ~10 min)
2. **Fork already exists?** System reuses it (no duplicate fork created)
3. **Want to test?** Use `octocat/Hello-World` (small, fast)
4. **Stuck on analysis?** Check Terminal 1 output, may have errors
5. **Want to skip approval checks?** Use "Approve All" button
6. **Changed your mind?** Delete `human_approval.json` to restart

---

## 🎓 Learning Path

1. Read this file (5 min)
2. Follow Quick Start above (5 min)
3. Run with your own repo (5-10 min)
4. Read UNIFIED_WORKFLOW.md for details (15 min)
5. Try with a public repo (contribution test)
6. Integrate with GitHub Actions (optional)

---

## ✅ Status

| Item | Status |
|------|--------|
| Core functionality | ✅ Complete |
| Web UI | ✅ Production-ready |
| Auto-fork | ✅ Tested |
| PR creation | ✅ Tested |
| Real-time updates | ✅ Working |
| Error handling | ✅ Implemented |
| Documentation | ✅ Comprehensive |

---

**Branch:** `feature/github-integration` (Unified)  
**Last Updated:** 2025-11-18  
**Status:** ✅ Ready to Use  
**Recommendation:** Start with Branch 1 (this one) 👈

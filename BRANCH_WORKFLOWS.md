# Auto-Maintainer-X: Two Workflows

This project now supports **two different workflows** depending on your use case:

## 🌳 Branch Comparison

### Branch 1: `feature/github-integration` (Current)
**For: Repos you own or control**

Workflow:
1. Provide local path or GitHub URL
2. Orchestrator clones and analyzes
3. Review findings on web UI
4. Approve or Reject
5. **Auto-merge to your repo's main branch**

Use Case:
- Your own repositories
- Team repositories (you have write access)
- Private repositories
- Internal projects

Commands:
```bash
git checkout feature/github-integration

# Terminal 1
python orchestrator.py --repo https://github.com/yourusername/yourrepo.git --output results.json

# Terminal 2
python webui/app.py
# Open http://localhost:8000
# Click "✓ Approve & Merge" or "⚡ Approve All & Merge"
```

**Key Features:**
- ✅ Analyze your own repos
- ✅ Two approval buttons (individual or bulk)
- ✅ Auto-merge to your fork/repo
- ✅ Real-time merge status
- ✅ Deploy script support

---

### Branch 2: `feature/fork-and-pr` (New)
**For: Public repos you want to contribute to**

Workflow:
1. Open web UI
2. Paste public repo GitHub URL
3. System auto-forks to your account
4. Orchestrator analyzes the fork
5. Review findings on web UI
6. Click "✅ Approve All & Create PR"
7. **Auto-creates PR to original repo**

Use Case:
- Open source projects
- Public repositories (any owner)
- Community contributions
- Learning/research on public code

Commands:
```bash
git checkout feature/fork-and-pr

# Terminal 1
export GITHUB_TOKEN=ghp_your_token
python webui/app_fork_pr.py
# Open http://localhost:8000
# Paste any public GitHub URL
```

**Key Features:**
- ✅ Input repo URL in web UI (no CLI)
- ✅ Auto-fork public repos
- ✅ Single "Approve All & Create PR" button
- ✅ Auto-creates PR to original repo
- ✅ Shows PR link on success
- ✅ No individual step approvals

---

## Side-by-Side Comparison

| Feature | `feature/github-integration` | `feature/fork-and-pr` |
|---------|-----------------------------|-----------------------|
| **Input Method** | CLI args (--repo URL) | Web UI form |
| **Repo Type** | Own or controlled | Any public repo |
| **Fork Needed?** | No | Yes (automatic) |
| **Approval UX** | Individual steps or bulk | Single bulk button only |
| **Output** | Merge to your repo | Create PR to original |
| **Prerequisites** | GITHUB_TOKEN (optional) | GITHUB_TOKEN (required) |
| **Setup Time** | 2 commands | 1 command |
| **Use Case** | Internal/team projects | Open source contributions |

---

## Detailed Workflow Examples

### Example 1: Using `feature/github-integration` (Your Own Repo)

**Scenario:** You want to analyze and improve your own GitHub repo.

```bash
# Step 1: Switch to the branch
git checkout feature/github-integration

# Step 2: Terminal 1 - Run orchestrator
python orchestrator.py \
  --repo https://github.com/yourusername/my-project.git \
  --output results.json

# Step 3: Terminal 2 - Start web UI
set RESULTS_PATH=results.json
python webui/app.py

# Step 4: Browser
# Open http://localhost:8000
# See all findings and recommendations
# Click "✓ Approve & Merge" or "⚡ Approve All & Merge"
# Watch as orchestrator auto-merges to main branch
```

**Result:** Your repo's main branch now has the improvements merged.

---

### Example 2: Using `feature/fork-and-pr` (Public Repo)

**Scenario:** You find an open source project and want to contribute improvements.

```bash
# Step 1: Switch to the branch
git checkout feature/fork-and-pr

# Step 2: Set your GitHub token
set GITHUB_TOKEN=ghp_your_personal_access_token
set GITHUB_REPO=yourusername/auto-maintainer-x

# Step 3: Start web UI
python webui/app_fork_pr.py

# Step 4: Browser
# Open http://localhost:8000
# Paste: https://github.com/torvalds/linux.git
# Click "🚀 Fork & Analyze"
# Wait for analysis (1-5 minutes)
# Click "✅ Approve All & Create PR"
# See PR link: https://github.com/torvalds/linux/pull/12345
```

**Result:** A new PR created in the original repo with your analysis findings!

---

## API & Technical Details

### Branch 1: `feature/github-integration`

**Main Files:**
- `orchestrator.py` — Runs agents, waits for approval, triggers merge
- `webui/app.py` — Shows findings, approve/reject buttons, merge status
- `scripts/merge_and_deploy.py` — Merges PR to your repo

**Environment Variables:**
```bash
GITHUB_TOKEN          # GitHub token (optional, for private repos)
GITHUB_REPO           # Your repo (owner/repo)
RESULTS_PATH          # Where to save analysis
APPROVAL_FILE         # Approval decision file
MERGE_STATUS_FILE     # Merge status file
```

**Flow Diagram:**
```
CLI: orchestrator.py --repo URL
  ↓
Clone repo
  ↓
Run 8 agents (async)
  ↓
Save results.json
  ↓
Wait for human_approval.json
  ↓
[User opens http://localhost:8000]
[User clicks Approve]
  ↓
Call scripts/merge_and_deploy.py
  ↓
GitHub API: Merge PR to main
  ↓
Update merge_status.json
  ↓
Web UI shows success
```

---

### Branch 2: `feature/fork-and-pr`

**Main Files:**
- `webui/app_fork_pr.py` — Web UI with repo input, fork/PR workflow
- `tools/fork_pr_tool.py` — Fork and PR creation helpers
- `orchestrator.py` — Unchanged (runs on fork)

**Environment Variables:**
```bash
GITHUB_TOKEN          # GitHub token (REQUIRED)
GITHUB_REPO           # Your repo (for reference)
RESULTS_PATH          # Where to save analysis
APPROVAL_FILE         # Approval decision file
MERGE_STATUS_FILE     # Status file
PUBLIC_REPO_FILE      # Fork info storage
```

**Flow Diagram:**
```
Web UI: Paste https://github.com/owner/repo.git
  ↓
Click "🚀 Fork & Analyze"
  ↓
GitHub API: Fork repo to your account
  ↓
Clone fork locally
  ↓
Run orchestrator on fork
  ↓
Save results.json
  ↓
[User reviews findings]
[User clicks "Approve All & Create PR"]
  ↓
GitHub API: Create PR to original repo
  ↓
Update merge_status.json
  ↓
Web UI shows PR link
```

---

## Switching Between Branches

**From current (`feature/github-integration`):**
```bash
git checkout feature/fork-and-pr
```

**Back to current:**
```bash
git checkout feature/github-integration
```

**Check current branch:**
```bash
git branch --show-current
```

---

## Choosing the Right Branch

Ask yourself:

1. **Do I own/control the target repo?**
   - YES → Use `feature/github-integration`
   - NO → Use `feature/fork-and-pr`

2. **Do I want to merge changes automatically?**
   - YES → Use `feature/github-integration`
   - NO (I want PR) → Use `feature/fork-and-pr`

3. **Do I want CLI or web UI input?**
   - CLI args → Use `feature/github-integration`
   - Web form → Use `feature/fork-and-pr`

---

## Common Questions

**Q: Can I use both branches?**
A: Yes! They're independent. Clone the repo twice or switch branches as needed.

**Q: What if I want custom approval workflows?**
A: Edit `webui/app.py` (branch 1) or `webui/app_fork_pr.py` (branch 2).

**Q: Can I add more approval steps?**
A: Branch 1 supports individual approvals per finding. Branch 2 is designed for bulk approval (can be modified).

**Q: What about private repos?**
A: Branch 1 can handle private repos (needs `GIT_TOKEN`). Branch 2 only works with public repos.

**Q: Can I deploy after approval?**
A: Branch 1 supports `DEPLOY_SCRIPT` env var. Branch 2 is PR-creation focused.

---

## Next Steps

1. **Try Branch 1** with your own repo for team use
2. **Try Branch 2** with a public repo to contribute
3. **Customize** approval workflows as needed
4. **Integrate** with GitHub Actions CI/CD
5. **Deploy** to Docker/Kubernetes for production

---

**Documentation:** Last updated 2025-11-18
**Branches:** `feature/github-integration`, `feature/fork-and-pr`

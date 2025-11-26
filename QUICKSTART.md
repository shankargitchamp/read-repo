# End-to-End Workflow: GitHub Repo → Analysis → Approval → Merge

This is the **single most important file** showing how to use Auto-Maintainer-X as a fully automated end-to-end system.

## Quick Start (3 Steps)

### 1. Terminal A: Run Orchestrator (Auto-analysis + approval wait)
```bash
python orchestrator.py \
  --repo https://github.com/owner/repo.git \
  --output results.json
```

**What happens:**
- Clones the GitHub repo
- Runs all agents (scanner, dependency, PR recommendation, code quality, security, tests)
- Saves findings to `results.json`
- **Waits for human approval** (polls every 5 seconds for up to 1 hour)

### 2. Terminal B: Start Web UI (Human review & approval)
```bash
set RESULTS_PATH=results.json
set APPROVAL_FILE=human_approval.json
set MERGE_STATUS_FILE=merge_status.json
python webui\app.py
```

Then open http://localhost:8000 in your browser.

**On the UI:**
- See all agent findings and PR recommendations
- Review the analysis results
- Click **"✓ Approve & Merge"** or **"✗ Reject"**
- Watch real-time merge status updates

### 3. Approval Triggers Merge (Automatic)
When you approve on the web UI:
- Approval is written to `human_approval.json`
- Orchestrator detects it and automatically calls `scripts/merge_and_deploy.py`
- Merge status updates in real-time on the web UI

## Full Workflow Diagram
```
GitHub Repo URL
      ↓
Orchestrator (Terminal A)
  ├─ Clone repo
  ├─ Run all agents
  ├─ Save results.json
  └─ Wait for approval
      ↓
    (Your Review)
      ↓
Web UI (Terminal B)
  ├─ Display findings
  ├─ Show PR recommendations
  └─ Approve/Reject buttons
      ↓
  [You click Approve]
      ↓
Orchestrator (Auto-triggers)
  ├─ Detect human_approval.json
  ├─ Call merge_and_deploy.py
  ├─ Merge PR via GitHub API
  ├─ Run deploy script (if configured)
  └─ Update merge_status.json
      ↓
Web UI (Real-time)
  └─ Show merge success/failure status
```

## Environment Variables (Optional)

For merge/deploy to work, set these before running:
```bash
set GITHUB_TOKEN=ghp_your_token
set GITHUB_REPO=owner/repo
set DEPLOY_SCRIPT=deploy.sh  # optional
```

The orchestrator extracts PR number from results, so you don't need to set `PR_NUMBER` manually.

## Local Demo (Without GitHub)

Test the entire flow locally using the bundled demo repo:

```bash
# Terminal A
python orchestrator.py --repo demo_repo --output results.json

# Terminal B (in another terminal)
python webui\app.py
```

Then visit http://localhost:8000 and test approve/reject flow.

## Docker Compose (Production-like)

For a near-production setup with Postgres and proper isolation:

```bash
docker-compose build
docker-compose up -d

# Run orchestrator inside container
docker-compose exec orchestrator python orchestrator.py --repo demo_repo --output results.json

# Access UI at http://localhost:8000
```

## Merge & Deploy Options

### Option 1: Simple Merge (GitHub API only)
- Merges the PR to the default branch
- Set `GITHUB_TOKEN` and `GITHUB_REPO`

### Option 2: Merge + Deploy
- After merge, runs a custom deploy script
- Set `DEPLOY_SCRIPT` to path of your deploy script (e.g., `deploy.sh`)

### Option 3: No Deploy
- Just merges the PR
- No deploy script required

## Troubleshooting

**Q: Web UI shows "No results found"**
- A: Orchestrator hasn't finished yet. Wait a few seconds or check Terminal A for errors.

**Q: Approve/Reject buttons are disabled**
- A: You already made a decision. Refresh the page or delete `human_approval.json` to reset.

**Q: Merge failed**
- A: Check `GITHUB_TOKEN`, `GITHUB_REPO`, and PR number are correct. Ensure token has repo write permissions.

**Q: Orchestrator takes too long**
- A: First run clones the repo and runs all agents. Subsequent runs will use cached results if available.

## API Endpoints (For Integration)

If you want to integrate with other tools:

- `GET /` — Human-friendly approval UI
- `GET /api/results` — Get results JSON
- `GET /api/merge-status` — Get current merge status
- `POST /approve` — Submit approval decision (form data: `decision=approve` or `decision=reject`)

## Next Steps

- Integrate with GitHub Actions CI/CD
- Add database persistence for approval history
- Customize agent thresholds and scoring
- Add notifications (Slack, email) for approval/merge events

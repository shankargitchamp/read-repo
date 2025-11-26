# Merge and Deploy Automation

This script automates merging a PR via the GitHub API and running a deployment script after human approval.

## Usage

Set the following environment variables:
- `GITHUB_TOKEN`: GitHub personal access token with repo permissions
- `GITHUB_REPO`: Repository in `owner/repo` format
- `PR_NUMBER`: Pull request number to merge
- `APPROVAL_FILE`: Path to human approval file (default: `human_approval.json`)
- `DEPLOY_SCRIPT`: Path to deployment script (optional)

Run the script:
```bash
python scripts/merge_and_deploy.py
```

## Integration
- Call this script after human approval is recorded by the web UI.
- If approved, merges the PR and runs the deploy script if provided.

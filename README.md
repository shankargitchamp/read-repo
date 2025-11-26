# Auto-Maintainer-X: Automated PR Analysis & Recommendation System

An intelligent agent-based system that analyzes pull requests and recommends the best candidates for merge/deploy. Features fully **automated analysis** with **manual human approval gates** to ensure critical decisions are reviewed by humans.

## Overview

Auto-Maintainer-X processes repositories through a multi-stage automated pipeline:

1. **RepoScannerAgent** — Scan repo structure and find project manifests
2. **IssueTriageAgent** — Identify issues and problems
3. **DependencyAgent** — Check dependency health
4. **PRRecommendationAgent** — Discover and rank candidate PRs
5. **CodeQualityAgent** — Run static analysis (bandit, flake8) on each PR
6. **TestGenerationAgent** — Execute tests in isolated sandboxes (pytest)
7. **SecurityScanAgent** — Run security scans on each PR
8. **HumanInteractionAgent** — **HUMAN APPROVAL GATE** ⚠️
   - Collects all automated reports
   - Generates final recommendation
   - Displays to human maintainer for review
   - Human decides: accept, reject, or modify
   - **Only approved recommendations proceed** to merge/deploy

### Key Design Principle
Everything before the human gate is **fully automated and deterministic**. The human review step is the **critical decision point** — no automatic merges or deploys without explicit human approval.

## Quickstart

### Setup

1. **Clone and prepare environment:**
```bash
git clone https://github.com/surajg-05/AUTO-MAINTAINER-X.git
cd AUTO-MAINTAINER-X
python -m venv .venv
source .venv/bin/activate  # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

2. **Check environment:**
```bash
python -c "from tools.env_check import check_environment; check_environment(verbose=True)"
```

Expected output: ✓ All required tools and packages are available!

### Running on Demo Repo

```bash
# Run on included demo_repo
python orchestrator.py
```

Output: Results saved to `output/results_YYYYMMDD_HHMMSS.json`

### Running on Your GitHub Repository

#### Option 1: Local Repository
```bash
python orchestrator.py --repo /path/to/my-repo
```

#### Option 2: Remote GitHub Repository
```bash
# For public repos (no auth needed)
python orchestrator.py --repo https://github.com/owner/repo.git

# For private repos (requires GIT_TOKEN)
export GIT_TOKEN=ghp_your_personal_access_token_here
python orchestrator.py --repo https://github.com/owner/private-repo.git

# Checkout specific branch/tag
python orchestrator.py --repo https://github.com/owner/repo.git --ref develop
```

## Configuration

### Environment Variables

| Variable | Purpose | Required | Example |
|----------|---------|----------|---------|
| `GIT_TOKEN` | GitHub personal access token for cloning private repos | Optional | `ghp_abc123...` |
| `GITHUB_TOKEN` | GitHub API token for fetching PR data | Optional | `ghp_abc123...` |

### CLI Arguments

```
python orchestrator.py --help

Options:
  --repo PATH_OR_URL    Repository path (local) or GitHub URL (default: demo_repo)
  --ref GIT_REF         Git ref to checkout: branch, tag, or commit (for remote repos)
```

## Handling Patches and Diffs

### Converting Custom Patch Format to Git Diffs

The system comes with a patch converter script for the demo repository:

```bash
python scripts/convert_patches.py
```

This converts `demo_repo/prs/*.patch` files from the project's custom format to standard unified diffs (*.diff) that `git apply` can process.

You can also convert specific patch files:
```bash
python scripts/convert_patches.py demo_repo/prs/pr12.patch
```

### Working with GitHub PR Diffs

For real GitHub repositories, the system can:
- Fetch PR diffs via GitHub API (requires `GITHUB_TOKEN`)
- Generate diffs from git branches locally (no API needed)
- Apply diffs to temporary repo copies for analysis

## Output and Results

All analysis results are saved to `output/results_YYYYMMDD_HHMMSS.json` with:
- **timestamp** — When analysis completed
- **events** — Chronological records from all agents (up to 1000)
- **data** — Key-value data collected during analysis

Example event structure:
```json
{
  "ts": "2025-11-17T09:02:54.787",
  "type": "pr.quality",
  "payload": {
    "repo": "demo_repo",
    "report": {
      "candidate_id": "pr12",
      "findings": { "issues": [...] },
      "score": 80
    }
  }
}
```

## Human Approval Workflow

The final step (HumanInteractionAgent) presents a recommendation like:

```
Recommendation: top PR candidate {
  'candidate': {
    'id': 'pr12',
    'title': 'fix memory via free',
    'score': 80
  }
}
```

A human maintainer would then:
1. Review the recommendation and all supporting reports (in `results_*.json`)
2. Decide: **Accept** (merge/deploy), **Reject**, or **Modify** (apply conditions)
3. Only upon explicit approval does the system proceed with merge/deploy

## Architecture

### Agents (in `agents/`)
- **repo_scanner_agent.py** — Discover repo structure
- **issue_triage_agent.py** — Parse and categorize issues
- **dependency_agent.py** — Check package health
- **pr_recommendation_agent.py** — Find candidate PRs
- **code_quality_agent.py** — Static analysis
- **test_generation_agent.py** — Run tests
- **security_scan_agent.py** — Security checks
- **human_interaction_agent.py** — Final approval gate

### Services (in `services/`)
- **a2a_broker.py** — Event pub/sub system
- **memory_bank.py** — SQLite-based event store
- **git_service.py** — Clone and manage git repos
- **observability.py** — Logging

### Tools (in `tools/`)
- **patch_tool.py** — Apply patches to repo copies
- **github_tool.py** — Fetch PR data from GitHub API
- **static_analysis_tool.py** — Run bandit/flake8
- **sandbox_runner.py** — Execute tests safely
- **env_check.py** — Validate tools and dependencies

## Development

### Create a Feature Branch
```bash
git checkout -b feature/github-integration
```

### Running Tests
```bash
python -m pytest tests/
```

### Debugging
Check logs in `memory.db` (SQLite):
```bash
sqlite3 memory.db "SELECT ts, type, payload FROM events ORDER BY id DESC LIMIT 10;"
```

Or inspect JSON results:
```bash
cat output/results_*.json | jq '.events[] | select(.type == "pr.quality")'
```

## Requirements

### System Dependencies (required)
- `git` — for cloning and patch application
- `pytest` — for test execution
- `bandit` — for security scanning
- `flake8` — for code quality checks

### Python Packages
- See `requirements.txt`
- Optional: `requests` for GitHub API (auto-falls back to git)

### Installation

**Linux/Mac:**
```bash
# Using package managers
sudo apt-get install git python3-pytest bandit flake8  # Debian/Ubuntu
brew install git pytest bandit flake8  # macOS
```

**Windows:**
```powershell
# Using pip (recommended)
pip install pytest bandit flake8

# Or use chocolatey if available
choco install git
```

## Example Workflows

### Workflow 1: Analyze Local Repo
```bash
python orchestrator.py --repo ./my-project
```

### Workflow 2: Analyze Public GitHub Repo with Specific Branch
```bash
python orchestrator.py \
  --repo https://github.com/torvalds/linux.git \
  --ref linux-6.8
```

### Workflow 3: Analyze Private Repo with API Access
```bash
export GIT_TOKEN=ghp_your_token_here
export GITHUB_TOKEN=ghp_your_token_here

python orchestrator.py \
  --repo https://github.com/yourorg/private-repo.git \
  --ref main
```

Results with full GitHub PR metadata and diffs saved to `output/`.

## Troubleshooting

### Missing Tools
Run environment check to identify missing dependencies:
```bash
python -c "from tools.env_check import check_environment; check_environment(verbose=True)"
```

### Authentication Errors
- Ensure `GIT_TOKEN` is set for private repos
- Verify token has `repo` scope: https://github.com/settings/tokens
- For SSH, ensure SSH key is added to ssh-agent: `ssh-add ~/.ssh/id_rsa`

### Patch Application Fails
The system first tries `git apply` (for standard diffs), then falls back to a custom parser for project-specific patch formats. If both fail:
1. Check patch file format
2. Try converting custom patches: `python scripts/convert_patches.py`
3. Verify patch applies manually: `git apply --check patch_file`

### No Results Generated
Check `orchestrator.py` logs for errors:
```bash
python orchestrator.py --repo ./my-repo 2>&1 | grep ERROR
```

Inspect memory database:
```bash
sqlite3 memory.db "SELECT * FROM events LIMIT 5;"
```

## Contributing

Contributions welcome! Please:
1. Create a feature branch
2. Add tests for new functionality
3. Ensure environment check passes
4. Submit PR with clear description

## License

MIT (see LICENSE file)

## Support

For issues or questions:
- Check existing GitHub issues: https://github.com/surajg-05/AUTO-MAINTAINER-X/issues
- Review architecture docs in `docs/` (if available)
- Check agent implementations in `agents/`
# Web UI for Human Approval

A minimal FastAPI web service for reviewing orchestrator results and approving/rejecting PRs.

## Usage

1. Install dependencies:
   ```bash
   pip install -r webui/requirements.txt
   ```
2. Run the web server:
   ```bash
   python webui/app.py
   ```
3. Open your browser at http://localhost:8000

## Integration
- The orchestrator should check for `human_approval.json` after agent analysis and before merge/deploy steps.
- The results file path can be set via the `RESULTS_PATH` environment variable.

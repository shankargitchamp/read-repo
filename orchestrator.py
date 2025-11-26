import logging
import asyncio
import json
import os
import sys
import argparse
from datetime import datetime, timezone

from agents.repo_scanner_agent import RepoScannerAgent
from agents.issue_triage_agent import IssueTriageAgent
from agents.dependency_agent import DependencyAgent
from agents.pr_recommendation_agent import PRRecommendationAgent
from agents.code_quality_agent import CodeQualityAgent
from agents.test_generation_agent import TestGenerationAgent
from agents.security_scan_agent import SecurityScanAgent
from agents.human_interaction_agent import HumanInteractionAgent
from services.a2a_broker import A2ABroker
from services.memory_bank import MemoryBank
from services.git_service import get_git_service


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s"
)
logger = logging.getLogger("orchestrator")


def save_results(memory: MemoryBank, output_path: str = None) -> str:
    """
    Export all results from memory to a JSON file.
    Returns the path to the saved file.
    
    If output_path is provided, use it directly (unified results file).
    Otherwise, save to timestamped file in output/ directory.
    """
    # Collect all events and key-value data
    all_events = memory.get_events(limit=1000)
    
    # Get all keys from the kv store
    cur = memory.conn.cursor()
    cur.execute('SELECT key, value FROM kv')
    kv_pairs = {row[0]: json.loads(row[1]) for row in cur.fetchall()}
    
    # Build results object
    results = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "events": all_events,
        "data": kv_pairs
    }
    
    # Determine output path
    if output_path:
        filepath = output_path
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    else:
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)
        filename = f"results_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join(output_dir, filename)
    
    with open(filepath, 'w') as f:
        json.dump(results, f, indent=2)
    
    logger.info(f"orchestrator: results saved to {filepath}")
    return filepath


async def main(repo_source: str = "demo_repo", repo_ref: str = None, output_path: str = None):
    """
    Run the automated maintenance pipeline on a repository.

    Pipeline stages:
    1. RepoScannerAgent: Scan repo structure and find manifests
    2. IssueTriageAgent: Identify issues/problems
    3. DependencyAgent: Check dependencies
    4. PRRecommendationAgent: Find and rank candidate PRs
    5. CodeQualityAgent: Run static analysis on each PR candidate
    6. TestGenerationAgent: Run tests in sandbox
    7. SecurityScanAgent: Run security checks
    8. HumanInteractionAgent: Generate final recommendation
    9. **HUMAN APPROVAL GATE**: Wait for human decision on web UI
    10. Auto-trigger merge if approved (calls scripts/merge_and_deploy.py)

    Args:
        repo_source: Local path or GitHub URL (https://github.com/owner/repo.git)
        repo_ref: Git ref (branch, tag, commit) to checkout (for remote repos)
        output_path: File path for unified results output (e.g., results.json)
    """
    logger.info(f"orchestrator: starting run on {repo_source}")

    git_service = get_git_service()
    repo_path = repo_source
    repo_to_cleanup = None

    try:
        # If repo_source is a GitHub URL, clone it
        if repo_source.startswith('http://') or repo_source.startswith('https://'):
            logger.info(f"Cloning repository from {repo_source}")
            repo_path = git_service.clone_repo(repo_source, ref=repo_ref)
            repo_to_cleanup = repo_path
            logger.info(f"Repository cloned to {repo_path}")

        # Validate repo path exists
        if not os.path.isdir(repo_path):
            raise ValueError(f"Repository path does not exist: {repo_path}")

        # Initialize broker + memory and agents (event-driven)
        broker = A2ABroker()
        memory = MemoryBank()

        repo_scanner = RepoScannerAgent(broker, memory)
        issue_triage = IssueTriageAgent(broker, memory)
        dependency_agent = DependencyAgent(broker, memory)
        pr_recommender = PRRecommendationAgent(broker, memory)
        code_quality = CodeQualityAgent(broker, memory)
        test_generation = TestGenerationAgent(broker, memory)
        security_scan = SecurityScanAgent(broker, memory)
        human_interaction = HumanInteractionAgent(broker, memory)

        # 1. Scan repo → publishes 'repo.snapshot' and kicks off the event-driven pipeline
        await repo_scanner.scan(repo_path)

        # Allow background tasks spawned by the broker to run
        await asyncio.sleep(2)
        
        # Save results to unified file (for web UI to read)
        results_file = save_results(memory, output_path)
        logger.info(f"orchestrator: results saved to {results_file}")
        
        # 2. HUMAN APPROVAL GATE: Wait for human decision on web UI
        logger.info("orchestrator: waiting for human approval via web UI...")
        approval = await wait_for_approval()
        
        if approval and approval.get("decision") == "approve":
            logger.info("orchestrator: approval received, triggering merge and deploy...")
            await trigger_merge_and_deploy(memory, results_file)
        else:
            logger.info("orchestrator: approval rejected or timed out, stopping pipeline")
            
        logger.info("orchestrator: run completed successfully")

    finally:
        # Clean up cloned repository if needed
        if repo_to_cleanup:
            logger.info(f"Cleaning up cloned repository: {repo_to_cleanup}")
            git_service.cleanup(repo_to_cleanup)


async def wait_for_approval(timeout: int = 3600) -> dict:
    """
    Poll for human approval file for up to timeout seconds.
    Returns the approval dict or None if timeout.
    """
    approval_file = "human_approval.json"
    start_time = datetime.now(timezone.utc)
    
    while True:
        elapsed = (datetime.now(timezone.utc) - start_time).total_seconds()
        if elapsed > timeout:
            logger.warning("orchestrator: approval timeout reached")
            return None
        
        if os.path.exists(approval_file):
            try:
                with open(approval_file) as f:
                    approval = json.load(f)
                logger.info(f"orchestrator: human approval received: {approval.get('decision')}")
                return approval
            except Exception as e:
                logger.error(f"orchestrator: error reading approval file: {e}")
        
        # Poll every 5 seconds
        await asyncio.sleep(5)


async def trigger_merge_and_deploy(memory: MemoryBank, results_file: str) -> None:
    """
    Trigger merge and deploy automation after human approval.
    """
    try:
        # Load results to extract PR number
        with open(results_file) as f:
            results = json.load(f)
        
        data = results.get("data", {})
        pr_ranking = data.get("pr_ranking", [])
        
        if not pr_ranking:
            logger.warning("orchestrator: no PR ranking found in results")
            return
        
        top_pr = pr_ranking[0]
        pr_number = top_pr.get("pr_number")
        
        if not pr_number:
            logger.warning("orchestrator: no PR number in top recommendation")
            return
        
        logger.info(f"orchestrator: triggering merge for PR #{pr_number}")
        
        # Call merge script
        env = os.environ.copy()
        env["PR_NUMBER"] = str(pr_number)
        env["APPROVAL_FILE"] = "human_approval.json"
        
        process = await asyncio.create_subprocess_exec(
            sys.executable, "scripts/merge_and_deploy.py",
            env=env,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await process.communicate()
        
        if process.returncode == 0:
            logger.info("orchestrator: merge and deploy completed successfully")
        else:
            logger.error(f"orchestrator: merge and deploy failed: {stderr.decode()}")
    
    except Exception as e:
        logger.error(f"orchestrator: error triggering merge/deploy: {e}", exc_info=True)


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Auto-Maintainer-X: Automated PR analysis and recommendation system",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze local repository
  python orchestrator.py --repo ./my-repo

  # Analyze GitHub repository (requires GIT_TOKEN env var for private repos)
  python orchestrator.py --repo https://github.com/owner/repo.git --ref main

  # Unified results file for web UI
  python orchestrator.py --repo ./my-repo --output results.json

  # Use default demo repo
  python orchestrator.py
        """
    )
    parser.add_argument(
        '--repo',
        type=str,
        default='demo_repo',
        help='Local repository path or GitHub URL (default: demo_repo)'
    )
    parser.add_argument(
        '--ref',
        type=str,
        default=None,
        help='Git ref to checkout (branch, tag, commit) - for remote repos'
    )
    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='Output file path for results (default: output/results_TIMESTAMP.json)'
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    try:
        asyncio.run(main(repo_source=args.repo, repo_ref=args.ref, output_path=args.output))
    except KeyboardInterrupt:
        logger.info("orchestrator: interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"orchestrator: fatal error: {e}", exc_info=True)
        sys.exit(1)

# tools/github_tool.py
"""
GitHub API tool for fetching PR information, diffs, and patches from GitHub repositories.
Requires GITHUB_TOKEN environment variable for authenticated requests (higher rate limits).
"""

import os
import re
from typing import Optional, List, Dict
from urllib.parse import urlparse
import subprocess
import json

try:
    import requests
except ImportError:
    requests = None

from services.observability import get_logger

logger = get_logger('github_tool')


class GitHubTool:
    """Tool to interact with GitHub repositories via API."""

    def __init__(self, token_env: str = 'GITHUB_TOKEN'):
        """
        Initialize GitHubTool.

        Args:
            token_env: Environment variable name for GitHub token (default: GITHUB_TOKEN)
        """
        self.token = os.getenv(token_env)
        self.base_url = 'https://api.github.com'
        self.session = None
        if requests:
            self.session = requests.Session()
            if self.token:
                self.session.headers.update({'Authorization': f'token {self.token}'})
            self.session.headers.update({'Accept': 'application/vnd.github.v3+json'})

    def parse_repo_url(self, url: str) -> tuple:
        """
        Parse GitHub repository URL into (owner, repo).

        Supports:
        - https://github.com/owner/repo
        - https://github.com/owner/repo.git
        - git@github.com:owner/repo.git

        Args:
            url: GitHub repository URL

        Returns:
            Tuple of (owner, repo)

        Raises:
            ValueError: If URL cannot be parsed as a GitHub repository
        """
        # Try https format
        match = re.match(r'https://github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$', url)
        if match:
            return match.group(1), match.group(2)

        # Try SSH format
        match = re.match(r'git@github\.com:([^/]+)/([^/]+?)(?:\.git)?$', url)
        if match:
            return match.group(1), match.group(2)

        raise ValueError(f"Could not parse GitHub URL: {url}")

    def fetch_pr_patch(self, owner: str, repo: str, pr_number: int) -> Optional[str]:
        """
        Fetch a pull request as a unified patch.

        Args:
            owner: GitHub repository owner
            repo: GitHub repository name
            pr_number: Pull request number

        Returns:
            Patch content as string, or None if fetch fails

        Raises:
            requests.RequestException: If API request fails (only if requests available)
            ValueError: If inputs are invalid
        """
        if not requests:
            logger.warning("requests library not installed; cannot fetch PR patches via API")
            return None

        if not isinstance(pr_number, int) or pr_number < 1:
            raise ValueError(f"Invalid PR number: {pr_number}")

        url = f'{self.base_url}/repos/{owner}/{repo}/pulls/{pr_number}'
        headers = {'Accept': 'application/vnd.github.v3.patch'}

        try:
            logger.info(f"Fetching PR patch: {owner}/{repo}#{pr_number}")
            response = self.session.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            logger.info(f"Successfully fetched PR patch for {owner}/{repo}#{pr_number}")
            return response.text
        except Exception as e:
            logger.error(f"Failed to fetch PR patch {owner}/{repo}#{pr_number}: {e}")
            return None

    def fetch_pr_info(self, owner: str, repo: str, pr_number: int) -> Optional[Dict]:
        """
        Fetch pull request metadata from GitHub.

        Args:
            owner: GitHub repository owner
            repo: GitHub repository name
            pr_number: Pull request number

        Returns:
            PR metadata dict (title, state, head.sha, etc.), or None if fetch fails

        Raises:
            requests.RequestException: If API request fails (only if requests available)
        """
        if not requests:
            logger.warning("requests library not installed; cannot fetch PR info via API")
            return None

        url = f'{self.base_url}/repos/{owner}/{repo}/pulls/{pr_number}'

        try:
            logger.info(f"Fetching PR info: {owner}/{repo}#{pr_number}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            logger.info(f"Successfully fetched PR info for {owner}/{repo}#{pr_number}")
            return response.json()
        except Exception as e:
            logger.error(f"Failed to fetch PR info {owner}/{repo}#{pr_number}: {e}")
            return None

    def list_open_prs(self, owner: str, repo: str, limit: int = 10) -> List[Dict]:
        """
        List open pull requests in a repository.

        Args:
            owner: GitHub repository owner
            repo: GitHub repository name
            limit: Maximum number of PRs to fetch (default: 10)

        Returns:
            List of PR metadata dicts, or empty list if fetch fails

        Raises:
            requests.RequestException: If API request fails (only if requests available)
        """
        if not requests:
            logger.warning("requests library not installed; cannot list PRs via API")
            return []

        url = f'{self.base_url}/repos/{owner}/{repo}/pulls'
        params = {'state': 'open', 'per_page': limit}

        try:
            logger.info(f"Fetching open PRs: {owner}/{repo} (limit: {limit})")
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            prs = response.json()
            logger.info(f"Found {len(prs)} open PRs in {owner}/{repo}")
            return prs
        except Exception as e:
            logger.error(f"Failed to list PRs for {owner}/{repo}: {e}")
            return []

    def fetch_pr_diff_via_git(self, repo_path: str, pr_number: int) -> Optional[str]:
        """
        Fetch PR diff using git commands (local fallback when API unavailable).

        This is a fallback method that uses git fetch to get a PR branch
        and generate a diff. Requires the repo to have GitHub as a remote.

        Args:
            repo_path: Local path to cloned repository
            pr_number: Pull request number

        Returns:
            Diff content as string, or None if fetch fails

        Raises:
            subprocess.CalledProcessError: If git commands fail
        """
        try:
            logger.info(f"Fetching PR #{pr_number} using git (fallback method)")

            # Fetch PR branch from GitHub
            # GitHub provides PR branches at refs/pull/<number>/head
            subprocess.run(
                ['git', '-C', repo_path, 'fetch', 'origin', f'pull/{pr_number}/head:pr-{pr_number}'],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )

            # Generate diff between main and PR branch
            diff_output = subprocess.run(
                ['git', '-C', repo_path, 'diff', 'origin/main', f'pr-{pr_number}'],
                check=True,
                capture_output=True,
                text=True
            )

            if diff_output.stdout:
                logger.info(f"Successfully fetched PR #{pr_number} diff via git")
                return diff_output.stdout
            else:
                logger.warning(f"PR #{pr_number} diff is empty")
                return None

        except Exception as e:
            logger.error(f"Failed to fetch PR #{pr_number} via git: {e}")
            return None


# Singleton-like access
_github_tool_instance = None


def get_github_tool(token_env: str = 'GITHUB_TOKEN') -> GitHubTool:
    """
    Get or create a GitHubTool instance.

    Args:
        token_env: Environment variable name for GitHub token

    Returns:
        GitHubTool instance
    """
    global _github_tool_instance
    if _github_tool_instance is None:
        _github_tool_instance = GitHubTool(token_env=token_env)
    return _github_tool_instance

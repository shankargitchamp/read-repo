# services/git_service.py
"""
Git service for cloning and managing repositories.
Supports authentication via GIT_TOKEN (GitHub personal access token) or SSH.
"""

import os
import tempfile
import shutil
import subprocess
from typing import Optional
from services.observability import get_logger

logger = get_logger('git_service')


class GitService:
    """Service to clone and manage git repositories."""

    def __init__(self, token_env: str = 'GIT_TOKEN'):
        """
        Initialize GitService.

        Args:
            token_env: Environment variable name for GitHub token (default: GIT_TOKEN)
        """
        self.token_env = token_env
        self.token = os.getenv(token_env)
        self.cloned_repos = []

    def clone_repo(self, url: str, ref: Optional[str] = None, depth: int = 1) -> str:
        """
        Clone a git repository into a temporary directory.

        Args:
            url: Repository URL (https://github.com/owner/repo.git or similar)
            ref: Optional git ref (branch, tag, commit) to checkout after cloning
            depth: Shallow clone depth (default: 1 for shallow clone; set to 0 for full)

        Returns:
            Path to cloned repository directory (will be cleaned up on cleanup_all())

        Raises:
            subprocess.CalledProcessError: If git clone fails
            ValueError: If URL is invalid
        """
        # Validate URL
        if not url or not isinstance(url, str):
            raise ValueError(f"Invalid repository URL: {url}")

        # Prepare clone URL with token if https and token available
        clone_url = self._prepare_clone_url(url)

        # Create temporary directory
        tmpdir = tempfile.mkdtemp(prefix='git_clone_')
        self.cloned_repos.append(tmpdir)

        try:
            logger.info(f"Cloning repository: {url} into {tmpdir}")

            # Build clone command
            cmd = ['git', 'clone']
            if depth > 0:
                cmd.extend(['--depth', str(depth)])
            cmd.extend([clone_url, tmpdir])

            # Run clone
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            logger.info(f"Successfully cloned repository to {tmpdir}")

            # Checkout specific ref if provided
            if ref:
                logger.info(f"Checking out ref: {ref}")
                subprocess.run(['git', '-C', tmpdir, 'fetch', 'origin', ref], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                subprocess.run(['git', '-C', tmpdir, 'checkout', ref], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                logger.info(f"Successfully checked out {ref}")

            return tmpdir

        except subprocess.CalledProcessError as e:
            self.cloned_repos.remove(tmpdir)
            shutil.rmtree(tmpdir, ignore_errors=True)
            logger.error(f"Failed to clone repository {url}: {e}")
            raise

    def cleanup(self, path: str) -> None:
        """
        Clean up a specific cloned repository.

        Args:
            path: Path to cloned repository to clean up
        """
        if path in self.cloned_repos:
            try:
                shutil.rmtree(path, ignore_errors=True)
                self.cloned_repos.remove(path)
                logger.info(f"Cleaned up repository: {path}")
            except Exception as e:
                logger.warning(f"Failed to cleanup {path}: {e}")

    def cleanup_all(self) -> None:
        """Clean up all tracked cloned repositories."""
        for path in list(self.cloned_repos):
            self.cleanup(path)
        logger.info("All cloned repositories cleaned up")

    def _prepare_clone_url(self, url: str) -> str:
        """
        Prepare clone URL with authentication if needed.

        For https URLs with a token, converts:
            https://github.com/owner/repo.git
        to:
            https://<token>@github.com/owner/repo.git

        For SSH or if no token available, returns URL unchanged.

        Args:
            url: Original repository URL

        Returns:
            URL with embedded token (if applicable) or original URL
        """
        if not self.token:
            return url

        if url.startswith('https://github.com/'):
            return url.replace('https://', f'https://{self.token}@')

        if url.startswith('https://'):
            return url.replace('https://', f'https://{self.token}@')

        # SSH URLs or other protocols: return as-is
        return url


# Singleton-like access
_git_service_instance = None


def get_git_service(token_env: str = 'GIT_TOKEN') -> GitService:
    """
    Get or create a GitService instance.

    Args:
        token_env: Environment variable name for GitHub token

    Returns:
        GitService instance
    """
    global _git_service_instance
    if _git_service_instance is None:
        _git_service_instance = GitService(token_env=token_env)
    return _git_service_instance

# tools/env_check.py
"""
Environment and dependency checker for Auto-Maintainer-X.
Validates required tools and libraries are installed and provides helpful diagnostics.
"""

import shutil
import subprocess
import sys
from typing import List, Dict

from services.observability import get_logger

logger = get_logger('env_check')


class EnvironmentChecker:
    """Check for required external tools and Python packages."""

    REQUIRED_TOOLS = ['git', 'pytest', 'bandit', 'flake8']
    OPTIONAL_TOOLS = ['gh']  # GitHub CLI

    REQUIRED_PACKAGES = []  # Python standard library only for core
    OPTIONAL_PACKAGES = ['requests']  # For GitHub API

    @staticmethod
    def check_tool(tool: str) -> bool:
        """
        Check if an external tool is installed and accessible.

        Args:
            tool: Tool name (e.g., 'git', 'pytest')

        Returns:
            True if tool is found in PATH, False otherwise
        """
        return shutil.which(tool) is not None

    @staticmethod
    def check_package(package: str) -> bool:
        """
        Check if a Python package is installed.

        Args:
            package: Package name (import name, e.g., 'requests')

        Returns:
            True if package can be imported, False otherwise
        """
        try:
            __import__(package)
            return True
        except ImportError:
            return False

    @staticmethod
    def get_tool_version(tool: str) -> str:
        """
        Try to get the version of an installed tool.

        Args:
            tool: Tool name

        Returns:
            Version string, or 'unknown' if unable to determine
        """
        try:
            result = subprocess.run(
                [tool, '--version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                return result.stdout.strip()
        except Exception:
            pass
        return 'unknown'

    @classmethod
    def check_all(cls) -> Dict[str, Dict[str, bool]]:
        """
        Check all required and optional tools/packages.

        Returns:
            Dictionary with results:
            {
                'tools': {'git': True, 'pytest': False, ...},
                'packages': {'requests': True, ...}
            }
        """
        results = {'tools': {}, 'packages': {}}

        # Check required tools
        for tool in cls.REQUIRED_TOOLS:
            results['tools'][tool] = cls.check_tool(tool)

        # Check optional tools
        for tool in cls.OPTIONAL_TOOLS:
            results['tools'][f'{tool} (optional)'] = cls.check_tool(tool)

        # Check required packages
        for pkg in cls.REQUIRED_PACKAGES:
            results['packages'][pkg] = cls.check_package(pkg)

        # Check optional packages
        for pkg in cls.OPTIONAL_PACKAGES:
            results['packages'][f'{pkg} (optional)'] = cls.check_package(pkg)

        return results

    @classmethod
    def report(cls, verbose: bool = False) -> bool:
        """
        Print environment check report to console.

        Args:
            verbose: If True, include versions and detailed info

        Returns:
            True if all required tools/packages are available, False otherwise
        """
        results = cls.check_all()
        all_required_ok = True

        print("\n" + "="*60)
        print("Auto-Maintainer-X Environment Check")
        print("="*60)

        # Report tools
        print("\nExternal Tools:")
        for tool, available in results['tools'].items():
            status = "✓ Found" if available else "✗ Missing"
            optional = " (optional)" in tool
            tool_name = tool.replace(" (optional)", "")

            if verbose and available:
                version = cls.get_tool_version(tool_name)
                print(f"  {status}: {tool_name:20s} {version}")
            else:
                print(f"  {status}: {tool_name}")

            if not available and not optional:
                all_required_ok = False

        # Report packages
        print("\nPython Packages:")
        for pkg, available in results['packages'].items():
            status = "✓ Installed" if available else "✗ Missing"
            optional = " (optional)" in pkg
            pkg_name = pkg.replace(" (optional)", "")
            print(f"  {status}: {pkg_name}")

            if not available and not optional:
                all_required_ok = False

        # Summary
        print("\n" + "-"*60)
        if all_required_ok:
            print("✓ All required tools and packages are available!")
        else:
            print("✗ Some required tools or packages are missing.")
            print("\nTo install missing tools:")
            print("  Linux/Mac: sudo apt install git pytest bandit flake8 (or brew install ...)")
            print("  Windows:   choco install git pytest (or use Python package managers)")
            print("\nTo install missing Python packages:")
            print("  pip install requests")

        print("="*60 + "\n")

        return all_required_ok

    @classmethod
    def validate_or_warn(cls, tool: str, use_anyway: bool = False) -> bool:
        """
        Check if a tool is available; warn if missing.

        Args:
            tool: Tool name
            use_anyway: If True, continue despite missing tool; if False, raise

        Returns:
            True if tool available, False if missing but use_anyway=True

        Raises:
            RuntimeError: If tool missing and use_anyway=False
        """
        if cls.check_tool(tool):
            return True

        msg = f"Required tool '{tool}' not found in PATH"
        if use_anyway:
            logger.warning(msg)
            return False
        else:
            raise RuntimeError(msg)


def check_environment(verbose: bool = False) -> bool:
    """
    Convenience function to run full environment check.

    Args:
        verbose: If True, include detailed version information

    Returns:
        True if all required tools available, False otherwise
    """
    return EnvironmentChecker.report(verbose=verbose)

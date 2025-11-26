import os

def resolve_pr_patch_path(repo: str, candidate_id: str) -> str:
    """
    Converts 'pr12' → '[repo]/prs/pr_12.patch'
    """
    # Extract numeric portion
    num = ''.join(c for c in candidate_id if c.isdigit())
    return os.path.join(repo, "prs", f"pr_{num}.patch")

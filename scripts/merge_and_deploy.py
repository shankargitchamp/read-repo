import os
import json
import requests

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
REPO = os.getenv("GITHUB_REPO")  # Format: owner/repo
PR_NUMBER = int(os.getenv("PR_NUMBER", "0"))
APPROVAL_FILE = os.getenv("APPROVAL_FILE", "human_approval.json")
DEPLOY_SCRIPT = os.getenv("DEPLOY_SCRIPT")


def merge_pr():
    url = f"https://api.github.com/repos/{REPO}/pulls/{PR_NUMBER}/merge"
    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }
    response = requests.put(url, headers=headers)
    if response.status_code == 200:
        print("PR merged successfully.")
        return True
    else:
        print(f"Failed to merge PR: {response.text}")
        return False


def run_deploy():
    if DEPLOY_SCRIPT and os.path.exists(DEPLOY_SCRIPT):
        os.system(f"python {DEPLOY_SCRIPT}")
        print("Deploy script executed.")
    else:
        print("No deploy script found or specified.")


def main():
    if not os.path.exists(APPROVAL_FILE):
        print("No approval file found.")
        return
    with open(APPROVAL_FILE) as f:
        approval = json.load(f)
    if approval.get("decision") == "approve":
        if merge_pr():
            run_deploy()
    else:
        print("PR not approved. No merge or deploy.")

if __name__ == "__main__":
    main()

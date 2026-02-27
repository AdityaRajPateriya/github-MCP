import os
import re
import json
import asyncio
import httpx
from datetime import datetime
from typing import List, Dict, Any
from dotenv import load_dotenv
from pathlib import Path

# Get the directory where this script is located (src/pr_tracker/core.py)
SCRIPT_DIR = Path(__file__).parent.parent.parent.absolute()

# Load environment variables from .env file in project root
load_dotenv(SCRIPT_DIR / ".env")

# --- Configuration ---
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
GITHUB_USER = os.environ.get("GITHUB_USER", "AdityaRajPateriya")  # Default to your username

# --- Constants ---
STATUS_ICONS = {
    "merged": "🟣",
    "open": "🟢",
    "closed": "🔴",
    "draft": "⚪",
    "approved": "✅",
    "changes_requested": "⚠️",
    "review_required": "👀"
}

class GitHubTracker:
    def __init__(self, github_user: str | None = None):
        self.github_user = github_user or GITHUB_USER
        self.client = httpx.AsyncClient(
            headers={
                "Authorization": f"token {GITHUB_TOKEN}",
                "Accept": "application/vnd.github.v3+json"
            } if GITHUB_TOKEN else {}
        )
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()
    
    async def fetch_user_repos(self) -> List[Dict]:
        """Fetch all repositories for the configured GitHub user."""
        if not GITHUB_TOKEN:
            print("⚠️  No GITHUB_TOKEN found. Cannot fetch repositories.")
            return []
        
        if not self.github_user:
            print("⚠️  No github_user configured in services.json")
            return []
        
        url = f"https://api.github.com/users/{self.github_user}/repos?per_page=100"
        try:
            response = await self.client.get(url)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching repositories for {self.github_user}: {e}")
            return []

    def parse_branch_type(self, branch_name: str) -> str:
        """
        Determines the type of PR based on branch name.
        Conventions:
        - Feature: feature/TICKET-description
        - Release: release/PREX_YYYY_Version
        """
        if re.match(r"^feature\/.*", branch_name, re.IGNORECASE):
            return "Feature"
        elif re.match(r"^bugfix\/.*", branch_name, re.IGNORECASE):
            return "Bugfix"
        elif re.match(r"^hotfix\/.*", branch_name, re.IGNORECASE):
            return "Hotfix"
        elif re.match(r"^docs\/.*", branch_name, re.IGNORECASE):
            return "Docs"
        elif re.match(r"^chore\/.*", branch_name, re.IGNORECASE):
            return "Chore"
        elif re.match(r"^refactor\/.*", branch_name, re.IGNORECASE):
            return "Refactor"
        elif re.match(r"^release\/.*", branch_name, re.IGNORECASE):
            return "Release"
        elif branch_name in ["develop", "dev"]:
            return "Develop"
        elif branch_name in ["main", "master"]:
            return "Main"
        else:
            return "Other"

    async def fetch_prs(self, repo_full_name: str) -> List[Dict]:
        """Fetch PRs for a specific repository."""
        if not GITHUB_TOKEN:
            return []
        
        url = f"https://api.github.com/repos/{repo_full_name}/pulls?state=all&per_page=10"
        try:
            response = await self.client.get(url)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching PRs for {repo_full_name}: {e}")
            return []





    async def create_pr(self, repo_full_name: str, title: str, body: str, head: str, base: str) -> Dict:
        """Create a new Pull Request."""
        if not GITHUB_TOKEN:
            return {"error": "No GITHUB_TOKEN found"}
            
        url = f"https://api.github.com/repos/{repo_full_name}/pulls"
        data = {
            "title": title,
            "body": body,
            "head": head,
            "base": base
        }
        
        try:
            response = await self.client.post(url, json=data)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP Error: {e.response.text}"}
        except Exception as e:
            return {"error": str(e)}

    async def get_review_status(self, pr: Dict) -> Dict[str, List[str]]:
        """Fetch detailed review status with user names and return structured data."""
        result = {
            "approved": [],
            "changes_requested": [],
            "pending": []
        }
        
        if not GITHUB_TOKEN:
            return result
            
        try:
            # 1. Get pending reviewers
            result["pending"] = [r["login"] for r in pr.get("requested_reviewers", [])]
            
            # 2. Get completed reviews
            url = f"{pr['url']}/reviews"
            response = await self.client.get(url)
            response.raise_for_status()
            reviews = response.json()
            
            # Get latest state per user
            latest_reviews = {}
            for review in reviews:
                user = review["user"]["login"]
                state = review["state"]
                if state != "COMMENTED":
                    latest_reviews[user] = state
            
            # 3. Populate lists
            result["approved"] = [user for user, state in latest_reviews.items() if state == "APPROVED"]
            result["changes_requested"] = [user for user, state in latest_reviews.items() if state == "CHANGES_REQUESTED"]
            
            return result
                
        except Exception as e:
            print(f"Error fetching reviews: {e}")
            return result

    def format_status(self, pr: Dict) -> str:
        if pr.get("merged_at"):
            return "merged"
        return pr.get("state", "unknown")

    async def generate_report(self, filter_repos: List[str] | None = None):
        """Generate PR report for all user repositories or filtered list."""
        # Fetch all repositories
        repos = await self.fetch_user_repos()
        
        if not repos:
            return "No repositories found or unable to fetch repositories."
        
        # Filter if requested
        if filter_repos:
            repos = [r for r in repos if r["name"] in filter_repos]
        
        report = []
        # Columns: Repository | PR | Type | Branch (From -> To) | Status | Approved | Blocking/Pending | Title | URL
        header = "| Repository | PR | Type | Branch (From &rarr; To) | Status | Approved | Blocking/Pending | Title | URL |"
        separator = "|---|---|---|---|---|---|---|---|---|"
        report.append(header)
        report.append(separator)

        for repo in repos:
            repo_name = repo["name"]
            repo_full_name = repo["full_name"]
            
            prs = await self.fetch_prs(repo_full_name)
            
            if not prs:
                continue
                
            for pr in prs:
                branch_head = pr["head"]["ref"]
                branch_base = pr["base"]["ref"]
                
                pr_type = self.parse_branch_type(branch_head)
                status = self.format_status(pr)
                status_icon = STATUS_ICONS.get(status, "❓")
                
                review_data = await self.get_review_status(pr)
                
                # Format columns
                pr_link = f"[#{pr['number']}]({pr['html_url']})"
                
                approved_str = ", ".join(review_data["approved"]) if review_data["approved"] else "-"
                if review_data["approved"]:
                    approved_str = "✅ " + approved_str

                blocking = []
                if review_data["changes_requested"]:
                    blocking.append(f"⚠️ {', '.join(review_data['changes_requested'])}")
                if review_data["pending"]:
                    blocking.append(f"⏳ {', '.join(review_data['pending'])}")
                
                blocking_str = "; ".join(blocking) if blocking else "-"

                # Branch display: head -> base
                branch_display = f"`{branch_head}` &rarr; `{branch_base}`"
                
                row = f"| {repo_name} | {pr_link} | {pr_type} | {branch_display} | {status_icon} {status} | {approved_str} | {blocking_str} | {pr['title']} | {pr['html_url']} |"
                report.append(row)
        
        return "\n".join(report)

async def main():
    async with GitHubTracker() as tracker:
        # Test with all services in config
        table = await tracker.generate_report()
        print("\n" + table + "\n")

if __name__ == "__main__":
    asyncio.run(main())

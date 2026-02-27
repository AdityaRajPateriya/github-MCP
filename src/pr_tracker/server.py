import sys
from pathlib import Path

# Add project root to sys.path to allow running as script
# This must happen BEFORE importing src.pr_tracker.core
if __name__ == "__server__" or True:  # Apply always for robustness, or check if package
    project_root = Path(__file__).parent.parent.parent
    if str(project_root) not in sys.path:
        sys.path.append(str(project_root))

from mcp.server.fastmcp import FastMCP
from src.pr_tracker.core import GitHubTracker
from typing import List, Optional

# Initialize FastMCP Server
mcp = FastMCP("PR Tracker")

@mcp.tool()
async def get_pr_status(repos: Optional[List[str]] = None) -> str:
    """
    Fetches the status of Pull Requests for all repositories or filtered list.
    
    Args:
        repos: A list of repository names to check (e.g., ["my-repo", "another-repo"]). 
               If None, checks all repositories for the configured GitHub user.
    
    Returns:
        A formatted markdown table containing PR details, status, and type.
    """
    async with GitHubTracker() as tracker:
        # Debug logging (visible in MCP logs)
        import sys
        print(f"DEBUG: GitHub User: {tracker.github_user}", file=sys.stderr)
        print(f"DEBUG: Token present: {bool(tracker.client.headers.get('Authorization'))}", file=sys.stderr)
        
        report = await tracker.generate_report(repos)
    return report

@mcp.tool()
async def create_pr(repo: str, title: str, body: str, head: str, base: str = "main") -> str:
    """
    Create a new Pull Request.
    
    Args:
        repo: Repository name (e.g., "my-repo" or "owner/my-repo")
        title: PR Title
        body: PR Description
        head: Source branch (e.g., "feature/new-stuff")
        base: Target branch (default: "main")
    """
    async with GitHubTracker() as tracker:
        # Resolve full repo name if only name provided
        if "/" not in repo:
            repo = f"{tracker.github_user}/{repo}"
            
        result = await tracker.create_pr(repo, title, body, head, base)
        
        if "error" in result:
            return f"❌ Error creating PR: {result['error']}"
            
        return f"✅ PR Created! [#{result['number']}]({result['html_url']})\n\nTitle: {result['title']}"

if __name__ == "__main__":
    mcp.run()

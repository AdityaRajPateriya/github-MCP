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

if __name__ == "__main__":
    mcp.run()

import sys
import json
from pathlib import Path

# Add src to python path for testing
sys.path.append(str(Path(__file__).parent.parent / "src"))

# Test MCP server initialization
try:
    from mcp.server.fastmcp import FastMCP
    from pr_tracker.core import GitHubTracker
    
    mcp = FastMCP("PR Tracker")
    
    @mcp.tool()
    async def get_pr_status(repos: list = None) -> str:
        """Test tool"""
        return "Test successful"
    
    # Print server info
    print("✅ MCP Server initialized successfully")
    print(f"Server name: PR Tracker")
    print(f"Tools registered: get_pr_status")
    print(f"Python path: {sys.executable}")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

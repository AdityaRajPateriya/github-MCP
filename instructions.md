# PR Tracking Agent - Setup Instructions

## 1. Prerequisites
- **Python 3.11+** (Installed)
- **GitHub PAT** (Personal Access Token)

## 2. Configuration
The `services.json` file contains your repository mappings.
```json
{
  "services": {
    "auth-service": "my-org/auth-service",
    "payment-service": "my-org/payment-service"
  }
}
```
**Action**: Edit `services.json` to match your actual GitHub repositories.

## 3. Running the Server (Manual Test)
You can run the server locally to ensure it works.
```powershell
# Set your GitHub Token (PowerShell)
$env:GITHUB_TOKEN="your_github_pat_here"

# Run the server
& "C:\Program Files\Python311\python.exe" mcp_server.py
```

## 4. Connecting to your Editor (Agentic Workflow)
To use this with your AI assistant (e.g., in VS Code or Claude Desktop), you need to configure the MCP server command.

**Command**: `"C:\Program Files\Python311\python.exe"`
**Args**: `["d:\project\mcp_server.py"]`
**Environment**: `{"GITHUB_TOKEN": "your_token"}`

### Example Configuration (Generic MCP Client)
```json
{
  "mcpServers": {
    "pr-tracker": {
      "command": "C:\\Program Files\\Python311\\python.exe",
      "args": [
        "d:\\project\\mcp_server.py"
      ],
      "env": {
        "GITHUB_TOKEN": "ghp_xxxxxxxxxxxx"
      }
    }
  }
}
```

## 5. Usage
Once connected, you can ask your AI:
> "What is the status of PRs for auth-service?"
> "Give me a release table for all services."

The AI will output the table:

| Service | PR | Type | Branch | Status | Title |
|---|---|---|---|---|---|
| auth | #102 | Release | `release/PREX_..` | 🟣 Merged | Release v57 |

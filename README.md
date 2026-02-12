# 🚀 PR Tracker MCP Server

A powerful MCP (Model Context Protocol) server that brings your GitHub Pull Requests directly into your AI coding assistant (Claude, GitHub Copilot, etc.).

## ✨ Features

- **🔍 Auto-Discovery**: Finds all repositories in your GitHub account automatically.
- **📊 Comprehensive Report**:
    - **Status**: Open (🟢), Merged (🟣), Closed (🔴), Draft (⚪)
    - **Review Flow**: See exactly who approved (✅), requested changes (⚠️), or is pending (⏳).
    - **Branch Flow**: Visualizes `feature/x` &rarr; `main`.
    - **Type Detection**: Auto-detects Feature, Bugfix, Hotfix, Release, etc.
- **🔌 MCP Integration**: Works natively with Claude Desktop and GitHub Copilot.

## 📐 Architecture Flow

```mermaid
sequenceDiagram
    participant User as 👤 User
    participant AI as 🤖 AI Assistant
    participant MCP as 🔌 MCP Server
    participant GitHub as 🐙 GitHub API

    User->>AI: "Show PR status"
    AI->>MCP: Call tool: get_pr_status()
    MCP->>GitHub: GET /user/repos
    GitHub-->>MCP: List of Repos
    
    loop For each Repo
        MCP->>GitHub: GET /repos/{repo}/pulls
        GitHub-->>MCP: PR Details
        MCP->>GitHub: GET /pulls/{number}/reviews
        GitHub-->>MCP: Review Status
    end

    MCP-->>AI: Return Markdown Table
    AI-->>User: Display Formatted Report
```

## 🛠️ Setup Guide

### Prerequisites
1.  **Python 3.10+** installed.
2.  **GitHub Token**: A Fine-grained Personal Access Token (PAT).

### 1. Installation

```bash
# Clone the repo
git clone <your-repo-url>
cd pr_tracker

# Create virtual env
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration (`.env`)
Create a `.env` file in the root directory:

```env
GITHUB_TOKEN=ghp_your_token_here
GITHUB_USER=your_github_username
```

### 3. Usage with Claude Desktop

Add this to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "pr-tracker": {
      "command": "d:\\path\\to\\project\\.venv\\Scripts\\python.exe",
      "args": ["d:\\path\\to\\project\\src\\pr_tracker\\server.py"]
    }
  }
}
```

*Note: Replace paths with your actual absolute paths.*

You can update the claude_desktop_config.json file to add more servers and add claude code extesnion in vscode and use the copilot chat to get the pr status and release table. pr-tracker will be availabe in the tool list.
### 4. Running Manually

You can test the tracker directly from the CLI:

```bash
python -m src.pr_tracker.server
# OR for the CLI report:
python -m tests.test_core
```

## 📁 Project Structure

- `src/pr_tracker/core.py`: Main logic for fetching/parsing GitHub data.
- `src/pr_tracker/server.py`: MCP Server implementation.
- `tests/`: Unit and integration tests.

## 5. Usage
Once connected, you can ask your AI:
> "What is the status of PRs for auth-service?"
> "Give me a release table for all services."

The AI will output the table:

| Service | PR | Type | Branch | Status | Title |
|---|---|---|---|---|---|
| auth | #102 | Release | `release/PREX_..` | 🟣 Merged | Release v57 |

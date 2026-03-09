# Code Audit Tool - MVP

Autonomous code auditing tool using Claude AI with multi-agent orchestration.

## Project Status: MVP Development 🚧

Currently implementing **Phase 1: GitHub Connection**

## Quick Start

### 1. Setup Environment

```bash
cd code-audit-tool

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure GitHub Token

```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your GitHub token
# Get token from: https://github.com/settings/tokens
```

### 3. Test GitHub Connection

```bash
# Set your GitHub token
export GITHUB_TOKEN='your_github_token_here'

# Run test
python tests/test_github_connector.py
```

## Current Features

✅ **GitHub Connector** (Step 1 - Complete)
- Connect to public/private GitHub repositories
- Clone repositories locally
- Authenticate with personal access tokens
- Get file tree organized by programming language
- Read file contents
- Calculate repository statistics (LOC, file count, etc.)

## Architecture

See [ARCHITECTURE.md](/tmp/ARCHITECTURE.md) for full system design.

### Current Implementation

```
code-audit-tool/
├── src/
│   ├── github_connector.py    ✅ GitHub integration
│   ├── agents/                ⏳ Coming next
│   └── utils/                 ⏳ Coming next
├── tests/
│   └── test_github_connector.py ✅ GitHub tests
├── reports/                   📁 Audit reports output
└── requirements.txt           ✅ Dependencies
```

## Roadmap

- [x] Step 1: GitHub Connection Module
- [ ] Step 2: Code Analysis & Language Detection
- [ ] Step 3: Master Agent (Audit Coordinator)
- [ ] Step 4: Specialized Sub-Agents
- [ ] Step 5: Report Generation
- [ ] Step 6: CLI Interface
- [ ] Step 7: Integration Testing

## Usage Example (Coming Soon)

```python
from github_connector import GitHubConnector

# Connect to repository
connector = GitHubConnector(token='your_token')
result = connector.connect_repo(
    repo_url='https://github.com/username/repo',
    branch='main'
)

# Get repository stats
stats = connector.get_repo_stats()
print(f"Total files: {stats['total_files']}")
print(f"Languages: {stats['languages']}")

# Cleanup
connector.cleanup()
```

## Requirements

- Python 3.9+
- GitHub Personal Access Token
- Git installed on system

## License

MIT

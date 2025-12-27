# GitHub Actions Workflows

This directory contains GitHub Actions workflows for automated testing of MCP servers.

## Workflows

### 1. `pr-tests.yml` - PR Tests (Main Workflow)
- **Trigger**: Pull requests to `main`/`master` branches
- **Purpose**: Automatically detects changes in `mcp_servers/*` directories and runs tests for affected servers
- **Features**: 
  - Smart detection of changed directories
  - Matrix strategy for parallel testing
  - Comprehensive test summary

### 2. `detect-changed-servers.yml` - Detect Changed MCP Servers (Reusable)
- **Type**: Reusable workflow
- **Purpose**: Identifies which `mcp_servers/*` directories have been modified in a PR
- **Outputs**:
  - `changed-servers`: JSON array of changed server directory names
  - `has-changes`: Boolean indicating if any servers were changed

### 3. `run-server-tests.yml` - Run Server Tests (Reusable)
- **Type**: Reusable workflow  
- **Purpose**: Runs tests for a specific MCP server directory
- **Features**:
  - Sets up `uv` for dependency management
  - Validates directory structure
  - Installs dependencies with `uv sync`
  - Runs tests with `uv run pytest`

### 4. `manual-test.yml` - Manual Test Server
- **Trigger**: Manual workflow dispatch
- **Purpose**: Allows manual testing of specific MCP servers
- **Features**: Dropdown selection of available servers

### 5. `run-tbox-runner.yml` - TBox Runner Workflow
- **Trigger**: Manual workflow dispatch
- **Purpose**: Executes TBox Runner tests in containerized environment with MLHub integration
- **Features**: Runs in `project-m-copilot-tbox-runner:latest` container, automatically generates MLHub API keys, creates dynamic configuration files from input JSON, executes `uv run tbox-runner test_case.json`, and collects test outputs, logs, and configurations as downloadable artifacts

### 6. `create-feature-environment.yml` - Create Feature Environment
- **Trigger**: Manual workflow dispatch
- **Purpose**: Automates creation of a feature environment branch with PR and Codespace setup instructions
- **Requirements**: None - uses default GitHub token
- **Features**:
  - Automatically generates unique branch name (`feature-env/<uuid>`)
  - Automatically generates PR title (`Feature Environment <short-uuid>`)
  - Creates a new branch from `main`
  - Creates a Pull Request with:
    - 🚀 One-click Codespace creation button
    - 📚 Complete setup instructions
    - 💡 Tips for using the environment
  - User creates Codespace with one click from PR
- **Documentation**: See [CREATE_FEATURE_ENVIRONMENT.md](./CREATE_FEATURE_ENVIRONMENT.md) for detailed usage

### 7. `cleanup-codespace-on-pr-close.yml` - Cleanup Codespace on PR Close
- **Trigger**: Pull request closed (merged or not merged)
- **Purpose**: Automatically cleans up GitHub Codespaces when a PR is closed
- **Requirements**: Requires `CODESPACE_PAT` secret (see [SETUP.md](./SETUP.md))
- **Features**:
  - Identifies all Codespaces on the closed PR's branch
  - Deletes all associated Codespaces
  - Adds a comment to the PR confirming cleanup
  - Provides detailed summary of deleted resources
- **Documentation**: See [CLEANUP_CODESPACE.md](./CLEANUP_CODESPACE.md) for detailed usage

## Setup

### Create Feature Environment - No Setup Required! ✅

The **Create Feature Environment** workflow works out of the box with no additional setup needed. It creates a branch and PR with instructions for creating a Codespace manually.

### Cleanup Codespace (Optional)

The **Cleanup Codespace** workflow requires a Personal Access Token (PAT) for automatic cleanup:

📚 **See [SETUP.md](./SETUP.md) for optional PAT setup instructions**

**Note**: Without PAT setup, you can still:
- ✅ Create feature environments and PRs
- ✅ Create Codespaces manually from the PR
- ⚠️ Codespaces will need to be deleted manually (or auto-expire after 30 days)

## Usage

### Automatic Testing
Tests run automatically on pull requests. The workflow will:
1. Detect which `mcp_servers/*` directories have changes
2. Run tests in parallel for all changed servers
3. Provide a summary of results

### Manual Testing
To manually test a specific server:
1. Go to Actions tab in GitHub
2. Select "Manual Test Server" workflow
3. Click "Run workflow"
4. Choose the server to test from dropdown
5. Click "Run workflow"

### Creating Feature Environment
To create a feature environment with PR and Codespace for testing:

**Step 1: Run the workflow**
1. Go to **Actions** tab in GitHub
2. Select **"Create Feature Environment"** workflow
3. Click **"Run workflow"**
4. Optionally fill in:
   - **PR body** (optional): Custom description for the PR
5. Click **"Run workflow"**

**Step 2: Create your Codespace**
1. Wait for the workflow to complete (~30 seconds)
2. Open the created PR (link in workflow summary)
3. Click the **"🚀 Create Codespace"** button in the PR description
4. Wait for Codespace to start (~2-3 minutes)
5. Server starts automatically on port 8080
6. Set port 8080 to **public** in the Ports tab
7. Use the forwarded URL with MCP Viewer

**Note**: Branch name and PR title are automatically generated:
- Branch format: `feature-env/<uuid>`
- PR title format: `Feature Environment <short-uuid>`

For detailed documentation, see [CREATE_FEATURE_ENVIRONMENT.md](./CREATE_FEATURE_ENVIRONMENT.md).

### Feature Environment Lifecycle

The workflows provide a complete feature environment lifecycle:

```
┌─────────────────────────────────────────────────────────────┐
│                Feature Environment Lifecycle                │
└─────────────────────────────────────────────────────────────┘

   1. Create Branch & PR (Automatic)
      └─> Run "Create Feature Environment" workflow
          ├─> Generates unique branch name (feature-env/<uuid>)
          ├─> Generates PR title (Feature Environment <short-uuid>)
          ├─> Creates branch from main
          ├─> Creates Pull Request with:
          │   ├─> 🚀 One-click Codespace creation button
          │   ├─> 📚 Setup instructions
          │   └─> 💡 Usage tips

   2. Create Codespace (Manual - One Click)
      └─> Click "Create Codespace" button in PR
          ├─> Codespace starts automatically
          ├─> Server runs automatically
          ├─> Watchdog monitors server
          └─> Set port 8080 to public manually

   3. Work (Manual)
      └─> Develop and test in Codespace
          ├─> Use MCP Viewer with server URL
          ├─> Make changes and test
          └─> Commit and push

   4. Close (Manual)
      └─> Close or merge Pull Request

   5. Cleanup (Optional - Manual or Automatic*)
      └─> Delete Codespace
          ├─> Manual: Delete from GitHub UI
          └─> Automatic*: Via cleanup workflow (requires PAT setup)
```

**Benefits**:
- ✅ No setup required - works immediately
- ✅ One-click Codespace creation from PR
- ✅ Automatic server startup and monitoring
- ✅ Clear instructions in every PR
- ✅ Optional automatic cleanup (with PAT setup)

## Server Requirements

For a server to be testable, it must have:
- `mcp_servers/[server-name]/pyproject.toml` file
- Test files that can be run with `uv run pytest`
- Proper `uv` project structure

## Examples

### Example PR Workflow Run
```
✅ Changes detected in: external_teleco_agent, internal_healthcare_agent
🧪 Running tests in parallel...
✅ external_teleco_agent: All tests passed
✅ internal_healthcare_agent: All tests passed
✅ Summary: All tests passed for changed servers
```

### Example Manual Test
```
Server: external_teleco_agent
📦 Installing dependencies...
🧪 Running tests...
✅ Tests passed
```

## Troubleshooting

### Common Issues
1. **"pyproject.toml not found"**: Ensure the server directory has a valid `pyproject.toml`
2. **"uv sync failed"**: Check dependencies in `pyproject.toml` are valid
3. **"Tests failed"**: Review test output in the workflow logs

### Adding New Servers
To add a new server to the manual test dropdown:
1. Edit `.github/workflows/manual-test.yml`
2. Add the server name to the `options` list under `server-name`

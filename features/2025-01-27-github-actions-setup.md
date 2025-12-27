# GitHub Actions Setup for MCP Server Testing

This guide explains how to set up automated testing for MCP servers using the created GitHub Actions workflows.

## Overview

The system consists of 4 workflows that work together to provide comprehensive testing:

1. **`pr-tests.yml`** - Main workflow triggered on PRs
2. **`detect-changed-servers.yml`** - Detects which servers changed (reusable)
3. **`run-server-tests.yml`** - Runs tests for specific servers (reusable)  
4. **`manual-test.yml`** - Manual testing workflow

## Features

### 🔍 Smart Change Detection
- Only tests servers that have actual changes
- Compares PR head vs base to identify modified `mcp_servers/*` directories
- Prevents unnecessary test runs

### ⚡ Parallel Testing
- Uses GitHub's matrix strategy to run tests in parallel
- Each changed server gets its own test job
- Faster feedback on PR status

### 📦 Automatic Dependency Management
- Sets up `uv` automatically
- Installs dependencies with `uv sync`
- No manual setup required

### 🛠 Manual Testing
- Workflow dispatch for testing specific servers
- Dropdown menu with all available servers
- Useful for debugging and development

## Usage

### For PR Testing (Automatic)

The workflow triggers automatically when:
- A pull request is opened
- Commits are pushed to an existing PR
- Target branch is `main` or `master`

The workflow will:
1. Detect changed servers in `mcp_servers/*` directories
2. Run `uv run pytest` in each changed server directory
3. Report results in the PR checks

### For Manual Testing

1. Go to your repository's **Actions** tab
2. Select **"Manual Test Server"** from the workflow list
3. Click **"Run workflow"** button
4. Choose the server to test from the dropdown
5. Click **"Run workflow"** to start

### Example Scenarios

#### Scenario 1: Single Server Change
```bash
# Files changed in PR:
mcp_servers/external_teleco_agent/src/app.py
mcp_servers/external_teleco_agent/test_cases/TC-001.json

# Result: Only external_teleco_agent tests run
```

#### Scenario 2: Multiple Servers Changed
```bash
# Files changed in PR:
mcp_servers/external_teleco_agent/src/app.py
mcp_servers/internal_healthcare_agent/tests/test_billing.py
scripts/some_script.sh

# Result: Both external_teleco_agent and internal_healthcare_agent tests run
# scripts/ changes are ignored
```

#### Scenario 3: No Server Changes
```bash
# Files changed in PR:
README.md
common/some_utility.py

# Result: No tests run, workflow completes successfully
```

## Requirements

### Server Directory Structure
Each testable server must have:
```
mcp_servers/[server-name]/
├── pyproject.toml          # Required: uv project file
├── src/                    # Source code
├── tests/                  # Test files
└── test_cases/            # Optional: test cases
```

### Test Command
Tests are run using:
```bash
cd mcp_servers/[server-name]
uv run pytest
```

Your `pyproject.toml` should include `pytest` as a dependency and be configured for your test structure.

## Troubleshooting

### Common Issues

#### ❌ "Directory does not contain pyproject.toml"
**Solution**: Ensure your server directory has a valid `pyproject.toml` file:
```toml
[project]
name = "your-server-name"
dependencies = [
    "pytest",
    # other dependencies...
]
```

#### ❌ "uv sync failed"
**Solutions**:
- Check `pyproject.toml` syntax is valid
- Ensure all dependencies are available on PyPI
- Review dependency version constraints

#### ❌ "Tests failed"  
**Solutions**:
- Check test output in GitHub Actions logs
- Run tests locally: `cd mcp_servers/[server] && uv run pytest`
- Ensure test files are discoverable by pytest

#### ❌ "No changes detected" when there should be changes
**Solutions**:
- Ensure files are in `mcp_servers/*` directories
- Check that PR has commits (draft PRs may not trigger correctly)
- Verify base branch is correct

### Debugging Tips

1. **Check workflow logs**: Go to Actions tab → Click on failed run → Review logs
2. **Test locally**: Use the same commands the workflow uses:
   ```bash
   cd mcp_servers/your-server
   uv sync
   uv run pytest
   ```
3. **Validate structure**: Ensure your server follows the expected directory layout
4. **Manual test**: Use the manual test workflow to isolate issues

## Adding New Servers

When adding a new MCP server:

1. **Create the server directory**: `mcp_servers/new-server-name/`
2. **Add pyproject.toml**: Include pytest and other dependencies
3. **Add tests**: Create test files in `tests/` directory
4. **Update manual workflow**: Add server name to dropdown options in `.github/workflows/manual-test.yml`

## Advanced Configuration

### Customizing Test Commands
To run different test commands, modify the "Run tests" step in `.github/workflows/run-server-tests.yml`:

```yaml
- name: Run tests
  run: |
    echo "🧪 Running tests for ${{ inputs.server-name }}"
    uv run pytest --verbose --cov=src  # Add coverage
    # or
    uv run python -m pytest tests/     # Different test path
```

### Adding Test Artifacts
To save test results or coverage reports:

```yaml
- name: Upload test results
  uses: actions/upload-artifact@v4
  if: always()
  with:
    name: test-results-${{ inputs.server-name }}
    path: test-results.xml
```

### Environment Variables
Add environment variables for testing:

```yaml
- name: Run tests
  env:
    JWT_SECRET_KEY: ${{ secrets.TEST_JWT_SECRET }}
    TEST_MODE: "true"
  run: |
    uv run pytest
```

## Security Considerations

- The workflows run in GitHub's hosted runners
- No secrets are exposed unless explicitly configured
- Only PR changes from the same repository trigger workflows (external PRs require approval)
- `uv` manages dependencies in isolated environments

## Next Steps

After setup:
1. Create a test PR with changes to verify the workflow works
2. Add any missing servers to the manual test dropdown
3. Consider adding notifications or integration with your development tools
4. Monitor workflow performance and optimize as needed

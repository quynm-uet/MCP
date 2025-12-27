# Git Watchdog

Git Watchdog is an automated monitoring system that watches for changes in the git repository and automatically restarts the application when updates are detected.

## Overview

The watchdog process runs in the background and performs the following actions:
1. Every 10 seconds, fetches changes from the remote repository
2. Compares the local commit hash with the remote commit hash
3. If changes are detected:
   - Pulls the latest changes
   - Restarts the `external_retail_server_v3` application
   - Logs all actions

## Automatic Startup

In Codespaces and devcontainer environments, the watchdog starts automatically when the container starts. This is configured in `.devcontainer/devcontainer.json` via the `postStartCommand`:

```json
"postStartCommand": "scripts/start_server_background.sh 8080 && scripts/start_watchdog_background.sh 8080"
```

## Manual Usage

### Start Watchdog

Start the watchdog in background mode:
```bash
./scripts/start_watchdog_background.sh [port]
```

Or start it directly:
```bash
./scripts/git_watchdog.sh start [port]
```

### Stop Watchdog

```bash
./scripts/git_watchdog.sh stop
```

### Restart Watchdog

```bash
./scripts/git_watchdog.sh restart [port]
```

### Check Status

```bash
./scripts/git_watchdog.sh status
```

## Configuration

The watchdog configuration is defined in `scripts/git_watchdog.sh`:

- **CHECK_INTERVAL**: Time between checks (default: 10 seconds)
- **LOG_FILE**: Location of log file (default: `/tmp/git_watchdog.log`)
- **PID_FILE**: Location of PID file (default: `/tmp/git_watchdog.pid`)
- **DEFAULT_PORT**: Default port for server restart (default: 8080)

## Logs

All watchdog activity is logged to `/tmp/git_watchdog.log`. To view logs in real-time:

```bash
tail -f /tmp/git_watchdog.log
```

Example log output:
```
[2025-10-28 10:15:30] INFO: Git Watchdog started
[2025-10-28 10:15:30] INFO: Repository: /workspaces/project-m-copilot-mock-tools
[2025-10-28 10:15:30] INFO: Branch: main
[2025-10-28 10:15:30] INFO: Initial commit: abc123def456789...
[2025-10-28 10:15:30] INFO: Check interval: 10s
[2025-10-28 10:15:30] INFO: Checking for changes in origin/main (local: abc123d)
[2025-10-28 10:15:32] INFO: No changes detected (remote: abc123d)
[2025-10-28 10:15:42] INFO: Checking for changes in origin/main (local: abc123d)
[2025-10-28 10:15:44] INFO: No changes detected (remote: abc123d)
[2025-10-28 10:16:20] INFO: Checking for changes in origin/main (local: abc123d)
[2025-10-28 10:16:20] INFO: Changes detected in origin/main
[2025-10-28 10:16:20] INFO: Local:  abc123def456
[2025-10-28 10:16:20] INFO: Remote: def456abc789
[2025-10-28 10:16:20] INFO: Pulling changes...
[2025-10-28 10:16:22] SUCCESS: Successfully pulled changes
[2025-10-28 10:16:22] INFO: Restarting server...
[2025-10-28 10:16:35] SUCCESS: Server restarted successfully
[2025-10-28 10:16:45] INFO: Checking for changes in origin/main (local: def456a)
[2025-10-28 10:16:47] INFO: No changes detected (remote: def456a)
```

## Use Cases

### Development Workflow

The watchdog is particularly useful in the following scenario:

1. Developer makes changes in a separate PR branch
2. Changes are pushed to the remote repository
3. Codespace is configured to track that branch
4. Watchdog automatically detects the changes and updates the running application
5. No manual intervention needed - the application is always up-to-date

### Branch Tracking

The watchdog automatically tracks the current branch. To switch branches:

```bash
# Stop the watchdog
./scripts/git_watchdog.sh stop

# Switch branches
git checkout your-feature-branch

# Restart the watchdog (it will now track the new branch)
./scripts/start_watchdog_background.sh 8080
```

## Process Management

### Check if Running

```bash
# Check PID file
cat /tmp/git_watchdog.pid

# Check process status
ps aux | grep git_watchdog
```

### Kill Process

If the watchdog is not responding to the stop command:

```bash
kill $(cat /tmp/git_watchdog.pid)
```

Or forcefully:

```bash
kill -9 $(cat /tmp/git_watchdog.pid)
```

## Troubleshooting

### Watchdog Not Detecting Changes

1. Check that git fetch is working:
   ```bash
   git fetch origin $(git branch --show-current)
   ```

2. Verify remote tracking:
   ```bash
   git branch -vv
   ```

3. Check logs for errors:
   ```bash
   tail -f /tmp/git_watchdog.log
   ```

### Server Not Restarting

1. Check server logs:
   ```bash
   tail -f /tmp/external_retail_server.log
   ```

2. Verify the restart script is working:
   ```bash
   ./scripts/start_server_background.sh 8080
   ```

### Multiple Watchdog Instances

If you accidentally started multiple watchdog instances:

```bash
# Find all watchdog processes
ps aux | grep git_watchdog

# Kill all instances
pkill -f git_watchdog
```

## Integration with Codespaces

The watchdog is designed to work seamlessly with GitHub Codespaces:

- Automatically starts when the Codespace is created
- Uses the Codespace's git credentials for fetching
- Logs are accessible via the standard log file
- No manual configuration required

## Security Considerations

- The watchdog uses `git fetch` which is read-only and safe
- `git pull` is only executed after verifying changes exist
- All operations are logged for audit purposes
- The watchdog runs with the same permissions as the user

## Performance Impact

The watchdog is designed to be lightweight:
- Minimal CPU usage (only active during fetch operations)
- Low memory footprint
- Configurable check interval to reduce network traffic
- Quiet git operations to avoid unnecessary output

## Future Enhancements

Potential improvements for the watchdog:
- [ ] Configurable git branch tracking
- [ ] Support for multiple servers
- [ ] Webhook-based updates (instead of polling)
- [ ] Email/Slack notifications on updates
- [ ] Rollback capability on failed restarts
- [ ] Health check integration


## GitHub Codespaces for this repo

This repository includes a GitHub Codespaces setup with automatic server startup.

### What's included
- `.devcontainer/devcontainer.json` with Ubuntu base image, Python 3.12, Node 20, Docker-in-Docker feature, and recommended VS Code extensions
- `.devcontainer/post-create.sh` to install `uv` and sync dependencies for `mcp_core` and `mcp-tools-library`
- **Automatic server startup**: `external_retail_server_v3` starts automatically on port 8080
- Port forwarding configured for port 8080 with notification on startup

### How to use

#### 1. Creating a Codespace
1. Open the repository on GitHub and click "Code" → "Create codespace on main"
2. The container will build automatically and install dependencies
3. **The `external_retail_server_v3` server will start automatically** in the background
4. You'll see a notification when port 8080 is forwarded - click to open the server URL

#### 2. Accessing the Server

Once the Codespace is ready, the server is automatically available at:

**Local URL (within Codespace):**
```
http://localhost:8080
```

**Public URL (from browser):**
```
https://{codespace-name}-8080.{github-domain}
```

You'll see the URL in the terminal output when the server starts, or check the "Ports" tab in VS Code.

**Useful endpoints:**
- Health check: `/health`
- API documentation: `/docs`
- OpenAPI spec: `/openapi.json`

#### 3. Managing the Server

Use the provided management script to control the server:

```bash
# Check server status
./scripts/manage_server.sh status

# Stop the server
./scripts/manage_server.sh stop

# Start the server
./scripts/manage_server.sh start

# Restart the server
./scripts/manage_server.sh restart

# View logs
./scripts/manage_server.sh logs

# Follow logs in real-time
./scripts/manage_server.sh logs follow

# Show help
./scripts/manage_server.sh help
```

#### 4. Running Other Servers

To run other MCP servers manually:

```bash
./scripts/run-server.sh mcp_servers/salesforce
./scripts/run-server.sh mcp_servers/outlook
```

### Server Details

The auto-started server configuration:
- **Server**: `external_retail_server_v3`
- **Port**: 8080
- **Logs**: `/tmp/external_retail_server.log`
- **PID file**: `/tmp/external_retail_server.pid`
- **Auto-start**: On every Codespace start (via `postStartCommand`)

### Troubleshooting

**Server not responding?**
```bash
# Check status
./scripts/manage_server.sh status

# View recent logs
./scripts/manage_server.sh logs 100

# Restart server
./scripts/manage_server.sh restart
```

**Port forwarding not working?**
1. Check the "Ports" tab in VS Code
2. Ensure port 8080 is listed and visibility is set to "Public"
3. Click the globe icon to open the forwarded URL

**Server failed to start?**
```bash
# Check the logs for errors
./scripts/manage_server.sh logs

# Try starting manually
./scripts/manage_server.sh start
```

### Notes
- The workspace uses `uv` for Python dependency management
- Server runs in background with automatic health checks
- Logs are available at `/tmp/external_retail_server.log`
- The server uses JWT authentication (dev-secret-key by default)
- Port forwarding is automatically configured with notifications



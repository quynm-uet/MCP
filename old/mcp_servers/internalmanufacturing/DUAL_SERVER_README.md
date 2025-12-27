# Manufacturing MCP Dual Server

This implementation provides a dual-server architecture for the Manufacturing MCP system using the StreamableHTTPSessionManager approach, matching the architecture of the example-mock-tools-server.

## Architecture

The dual server maintains two separate MCP server instances:
- **Part 1**: Handles production, quality, maintenance, analytics, and knowledge management tools
- **Part 2**: Handles IoT, inventory, compliance, and supplier management tools

Each part:
- Has its own MCP server instance
- Manages its own tools independently
- Uses StreamableHTTPSessionManager for SSE (Server-Sent Events) responses
- Is mounted at a separate endpoint

## Key Features

1. **StreamableHTTPSessionManager**: Uses the same session management approach as the example server
2. **SSE Format**: Returns responses in Server-Sent Events format (streamable)
3. **Independent Routing**: Each part handles its own tool routing
4. **Stateless Operation**: Both servers operate in stateless mode
5. **CORS Support**: Full CORS support for browser-based clients

## Endpoints

- `/` - Root endpoint showing server status
- `/health` - Health check endpoint
- `/part1/` - Part 1 MCP endpoint (production, quality, maintenance tools)
- `/part2/` - Part 2 MCP endpoint (IoT, inventory, compliance tools)

## Running the Server

### Local Development

```bash
# Using the startup script
./start-dual-server.sh

# Or directly with Python
python dual_server.py

# With custom host/port
MCP_HOST=127.0.0.1 MCP_PORT=3000 python dual_server.py
```

### Docker

```bash
# Build and run with Docker Compose
docker-compose -f docker-compose.dual.yml up --build

# Or build manually
docker build -f Dockerfile.dual -t mcp-dual-server .
docker run -p 8080:8080 -v $(pwd)/db_v2:/app/db_v2:ro mcp-dual-server
```

## Testing

Run the test suite to verify both parts are working:

```bash
python test_dual_server.py
```

The test script will:
1. Check health endpoints
2. Test Part 1 initialization, tool listing, and tool calls
3. Test Part 2 initialization, tool listing, and tool calls

## MCP Protocol Implementation

The server implements the MCP protocol with the following methods:

- `initialize` - Initialize the MCP session
- `tools/list` - List available tools for each part
- `tools/call` - Execute a specific tool

## Request Format

All requests should be sent as JSON-RPC 2.0 format:

```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "tool_name",
    "arguments": {
      "param1": "value1",
      "param2": "value2"
    }
  },
  "id": 1
}
```

## Response Format

When Accept header includes `text/event-stream`, responses are returned as SSE:

```
event: message
data: {"jsonrpc":"2.0","result":{...},"id":1}
```

Otherwise, responses are returned as standard JSON.

## Integration with Copilot Studio

To integrate with Copilot Studio:

1. Deploy the server with public accessibility (e.g., using ngrok)
2. Configure two separate connections in Copilot Studio:
   - Part 1: `https://your-domain/part1/`
   - Part 2: `https://your-domain/part2/`
3. Each part will appear as a separate tool provider

## Environment Variables

- `MCP_HOST` - Host to bind to (default: "0.0.0.0")
- `MCP_PORT` - Port to bind to (default: 8080)
- `PYTHONUNBUFFERED` - Set to 1 for unbuffered output

## Comparison with Previous Versions

This implementation differs from the custom implementations (v1-v4) by:
- Using the official StreamableHTTPSessionManager
- Mounting servers as ASGI applications instead of custom request handling
- Following the exact pattern from example-mock-tools-server
- Providing true SSE streaming responses

## Troubleshooting

1. **Server won't start**: Check if port 8080 is already in use
2. **Tools not loading**: Ensure db_v2 directory exists with proper JSON files
3. **SSE not working**: Verify Accept header includes "text/event-stream"
4. **Connection errors**: Check CORS settings and firewall rules
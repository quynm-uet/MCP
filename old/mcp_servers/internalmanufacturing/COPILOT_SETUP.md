# Manufacturing MCP Server Setup for Microsoft Copilot Studio

## Overview

This document outlines the complete setup for the unified Manufacturing MCP server that works with Microsoft Copilot Studio, addressing the 15-tool limitation through a dual-endpoint architecture within a single server process.

## Current Architecture: Unified Dual-Server (Latest)

### **Solution Architecture:**
```
Internet (ngrok) → Port 8001 → FastAPI Dual Server:
  ├── /part1/ → Manufacturing Tools Part 1 (13 tools: Production & Quality)
  └── /part2/ → Manufacturing Tools Part 2 (7 tools: IoT & Compliance)
```

### **Key Features:**
- **Single Process**: One Python process running on port 8001
- **Dual Session Managers**: Independent MCP StreamableHTTPSessionManager instances
- **Path-based Routing**: FastAPI mounts for `/part1/` and `/part2/`
- **Event-driven Synchronization**: Ensures session managers are ready before handling requests
- **98.44% Success Rate**: 568/577 tool calls successful across 112 test cases

## Server Configuration

### **Manufacturing Server Part 1** (`/part1/`)
**Tools (13 total):**
1. `get_mes_production_data` - Real-time production, OEE, and line data
2. `manage_sap_production` - SAP ERP integration and production operations
3. `get_sap_material_master` - SAP material master data retrieval
4. `analyze_quality_data` - Quality metrics and defect analysis
5. `execute_maximo_maintenance` - IBM Maximo maintenance operations
6. `generate_analytics_reports` - Comprehensive production analytics
7. `search_sharepoint_knowledge` - Knowledge base search and retrieval
8. `send_notifications` - General notification system
9. `analyze_spc_trends` - Statistical Process Control analysis
10. `analyze_qms_quality` - Quality Management System analysis
11. `generate_powerbi_dashboard` - PowerBI dashboard generation
12. `analyze_mttr_mtbf` - Equipment reliability metrics
13. `send_teams_notification` - Microsoft Teams notifications

### **Manufacturing Server Part 2** (`/part2/`)
**Tools (7 total):**
1. `get_azure_iot_analytics` - IoT sensor data and analytics
2. `query_wms_inventory` - Warehouse management system queries
3. `manage_ehs_compliance` - EHS compliance and safety management
4. `query_scm_suppliers` - Supplier chain management
5. `update_mes_operations` - MES operations updates
6. `calculate_operations_cost` - Operations cost calculations
7. `query_scada_system_data` - SCADA system monitoring and data

## Technical Implementation

### **Core Files:**
```
├── dual_server.py                     # Main unified server
├── manufacturing_mcp_sdk/
│   ├── server_part1.py               # Part 1 tools implementation
│   └── server_part2.py               # Part 2 tools implementation
├── start-dual-server.sh              # Startup script
├── openapi-mcp-part1.yaml           # Part 1 API specification
├── openapi-mcp-part2.yaml           # Part 2 API specification
└── db_v2/                            # Manufacturing data files
```

### **Session Manager Architecture:**
The dual server uses MCP's `StreamableHTTPSessionManager` with:
- **Background asyncio tasks** for each session manager
- **Event-based synchronization** (`session_ready_part1`, `session_ready_part2`)
- **Proper lifecycle management** via FastAPI's lifespan context manager
- **Independent tool routing** to appropriate server parts

### **Key Technical Features:**
- **JSON-RPC 2.0 Compliance**: Full protocol adherence
- **Server-Sent Events (SSE)**: Proper MCP streamable transport
- **CORS Support**: Full cross-origin resource sharing
- **Error Handling**: Comprehensive error responses and logging
- **Health Monitoring**: Built-in health check endpoints

## Deployment Commands

### **Quick Start (Recommended):**
```bash
# Start the unified dual server
./start-dual-server.sh

# Or run directly
python3 dual_server.py
```

### **Manual Start:**
```bash
# Set environment variables (optional)
export MCP_HOST=0.0.0.0
export MCP_PORT=8001

# Kill any existing processes
pkill -f "dual_server.py" || true

# Start the server
python3 dual_server.py
```

### **Health Checks:**
```bash
# Server health
curl http://localhost:8001/health

# Part 1 initialization
curl -X POST "http://localhost:8001/part1/" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{"tools":{}},"clientInfo":{"name":"test","version":"1.0.0"}},"id":1}'

# Part 2 tools list
curl -X POST "http://localhost:8001/part2/" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","method":"tools/list","params":{},"id":2}'
```

### **ngrok Tunnel Setup:**
```bash
# Start ngrok tunnel
ngrok http 8001

# Update OpenAPI specs with new ngrok URL
# Current URL: https://23e3-2a01-e0a-20b-fac0-d9c9-45c-97ee-166a.ngrok-free.app
```

## Copilot Studio Configuration

### **Step 1: Add MCP Server Part 1**
1. In Copilot Studio, go to **Settings** → **Generative AI** → **External connectors**
2. Click **Add connector** → **Model Context Protocol (MCP)**
3. Configure:
   - **Name**: `Manufacturing MCP - Part 1`
   - **URL**: `https://your-ngrok-url.ngrok-free.app/{connectionId}/part1/`
   - **API Definition**: Upload `openapi-mcp-part1.yaml`
   - **Authentication**: None

### **Step 2: Add MCP Server Part 2**
1. Repeat the process for Part 2
2. Configure:
   - **Name**: `Manufacturing MCP - Part 2` 
   - **URL**: `https://your-ngrok-url.ngrok-free.app/{connectionId}/part2/`
   - **API Definition**: Upload `openapi-mcp-part2.yaml`

### **Step 3: Update ngrok URL**
1. Get current ngrok URL: `curl -s http://localhost:4040/api/tunnels | jq '.tunnels[0].public_url'`
2. Update both OpenAPI files with the new URL in the `host` field
3. Re-upload the updated API definitions to Copilot Studio

### **Step 4: Test Integration**
1. In Copilot Studio, create a test topic
2. Add an action calling one of the MCP tools (e.g., `get_mes_production_data`)
3. Test with manufacturing scenarios

## JSON-RPC 2.0 Protocol

### **Required Headers:**
```
Content-Type: application/json
Accept: application/json, text/event-stream
ngrok-skip-browser-warning: true
```

### **Initialization Request:**
```json
{
  "jsonrpc": "2.0",
  "method": "initialize",
  "params": {
    "protocolVersion": "2024-11-05",
    "capabilities": {"tools": {}},
    "clientInfo": {"name": "copilot-studio", "version": "1.0.0"}
  },
  "id": 1
}
```

### **Tool Call Request:**
```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "get_mes_production_data",
    "arguments": {
      "line_id": "LINE-01",
      "timeframe": "current_shift",
      "metrics": ["oee", "availability"]
    }
  },
  "id": 3
}
```

## Troubleshooting

### **Common Issues:**

1. **Session Manager Not Ready**
   - Error: "Task group is not initialized"
   - Solution: Ensure session managers are properly initialized via lifespan context
   - Check logs for session manager startup messages

2. **Port Already in Use**
   - Error: "Address already in use"
   - Solution: `pkill -f "dual_server.py"` or change `MCP_PORT` environment variable

3. **Tool Call Failures**
   - Check specific tool logs in server output
   - Verify data files in `db_v2/` directory exist
   - Ensure proper JSON-RPC 2.0 format

4. **ngrok Connection Issues**
   - Verify ngrok tunnel is active: `curl http://localhost:4040/api/tunnels`
   - Update OpenAPI specs with current ngrok URL
   - Include `ngrok-skip-browser-warning: true` header

### **Debug Commands:**
```bash
# Check server status
ps aux | grep dual_server

# View server logs
python3 dual_server.py  # Run in foreground for full logs

# Test individual tools
curl -X POST "http://localhost:8001/part1/" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"tools/call","params":{"name":"get_mes_production_data","arguments":{"line_id":"LINE-01"}},"id":1}'

# Check ngrok status
curl -s http://localhost:4040/api/tunnels | jq
```

## Performance & Monitoring

### **Current Metrics (Latest Test Run):**
- **Total Tool Calls**: 577
- **Successful Calls**: 568 (98.44%)
- **Failed Calls**: 9 (1.56%)
- **Test Cases**: 112 total
- **Tool Coverage**: 20 tools across both parts

### **Key Performance Indicators:**
- Response time: < 2 seconds for most tool calls
- Session manager startup: < 5 seconds
- Memory usage: ~150MB per server part
- Concurrent request handling: Async-based

### **Monitoring Commands:**
```bash
# Server health check
curl http://localhost:8001/health

# Tool availability check
curl -X POST "http://localhost:8001/part1/" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"tools/list","params":{},"id":1}'
```

## Security Considerations

1. **Headers**: Always include `ngrok-skip-browser-warning: true` for ngrok
2. **CORS**: Properly configured for Copilot Studio origins
3. **Input Validation**: Handled by MCP framework and tool implementations
4. **Data Access**: Read-only access to JSON data files
5. **Authentication**: Currently none required (can be added as needed)

## Success Criteria

✅ **98.44% Test Pass Rate**: 568/577 tool calls successful  
✅ **Unified Architecture**: Single process with dual endpoints  
✅ **MCP Compliance**: Full JSON-RPC 2.0 and streamable transport support  
✅ **Session Manager Stability**: Proper asyncio lifecycle management  
✅ **Tool Coverage**: 20 manufacturing tools across production and compliance  
✅ **Copilot Studio Ready**: OpenAPI specs compatible with Power Platform  

## Legacy Architectures (Deprecated)

### **Previous Approaches:**
1. **Docker + nginx**: Multi-container setup with reverse proxy (deprecated)
2. **Separate uvicorn processes**: Individual server processes on different ports (deprecated)
3. **Environment variable approach**: FastMCP with MCP_HTTP_HOST/PORT (deprecated)

### **Why Unified Dual-Server is Current:**
- **Simplified deployment**: Single process, no Docker orchestration needed
- **Better resource management**: Shared memory and process resources
- **Improved reliability**: Single point of failure vs. multiple processes
- **Easier debugging**: All logs in one place, unified error handling
- **MCP compliance**: Proper session manager lifecycle management

## Next Steps

1. **Production Deployment**: Use current dual_server.py architecture
2. **Monitoring**: Implement comprehensive logging and metrics
3. **Scale Planning**: Add more server parts if tool count exceeds 30
4. **Documentation**: Keep OpenAPI specs synchronized with tool changes
5. **Testing**: Maintain >98% success rate through continuous validation 
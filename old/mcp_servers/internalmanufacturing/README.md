# Manufacturing MCP Server

A Model Context Protocol (MCP) server providing manufacturing intelligence tools for production, quality, maintenance, analytics, and supply chain management. Optimized for Microsoft Copilot Studio integration.

## Architecture

The server uses a unified dual-endpoint architecture with a Copilot Studio wrapper to handle protocol differences:

```
Copilot Studio → ngrok → copilot_wrapper.py (8002) → dual_server.py (8001)
                              ↓                           ↓
                    Handles empty JSON bodies      Part 1 & Part 2 endpoints
                    Adds required headers          with 20 total tools
```

## Structure

```
.
├── manufacturing_mcp_sdk/     # MCP server implementation
│   ├── server_part1.py       # Production, quality, maintenance tools (13)
│   └── server_part2.py       # IoT, inventory, compliance tools (7)
├── db_v2/                    # Manufacturing data files
│   └── *.json                # JSON data for various systems
├── testcases/                # Test case definitions
│   └── {1-112}/              # Individual test scenarios
├── dual_server.py            # Main unified MCP server
├── copilot_wrapper.py        # Wrapper for Copilot Studio compatibility
├── start-dual-server.sh      # Server startup script
├── openapi-mcp-part1.yaml    # OpenAPI spec for Part 1
└── openapi-mcp-part2.yaml    # OpenAPI spec for Part 2
```

## Quick Start

### 1. Start the Servers

```bash
# Start dual server (port 8001)
./start-dual-server.sh

# In another terminal, start the Copilot wrapper (port 8002)
python3 copilot_wrapper.py
```

### 2. Start ngrok Tunnel

```bash
# Create tunnel to wrapper port
ngrok http 8002
```

### 3. Configure Copilot Studio

1. Update the ngrok URL in both YAML files
2. In Copilot Studio, add two MCP connectors:
   - **Part 1**: `https://your-ngrok-url.ngrok-free.app/{connectionId}/part1/`
   - **Part 2**: `https://your-ngrok-url.ngrok-free.app/{connectionId}/part2/`
3. Upload the respective OpenAPI YAML files
4. Add custom header: `ngrok-skip-browser-warning: true`

## Available Tools

### Part 1 - Production & Quality (13 tools)
1. `get_mes_production_data` - Real-time production metrics and OEE
2. `manage_sap_production` - SAP ERP integration
3. `get_sap_material_master` - Material master data
4. `analyze_quality_data` - Quality metrics and defect analysis
5. `execute_maximo_maintenance` - IBM Maximo maintenance operations
6. `generate_analytics_reports` - Production analytics
7. `search_sharepoint_knowledge` - Knowledge base search
8. `send_notifications` - General notifications
9. `analyze_spc_trends` - Statistical Process Control
10. `analyze_qms_quality` - Quality Management System
11. `generate_powerbi_dashboard` - PowerBI dashboards
12. `analyze_mttr_mtbf` - Equipment reliability metrics
13. `send_teams_notification` - Microsoft Teams notifications

### Part 2 - IoT & Supply Chain (7 tools)
1. `get_azure_iot_analytics` - IoT sensor data and analytics
2. `query_wms_inventory` - Warehouse management queries
3. `manage_ehs_compliance` - EHS compliance management
4. `query_scm_suppliers` - Supply chain management
5. `update_mes_operations` - MES operations updates
6. `calculate_operations_cost` - Cost calculations
7. `query_scada_system_data` - SCADA system monitoring

## Testing

### Local Testing
```bash
# Test Part 1
curl -X POST http://localhost:8002/part1/ \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"tools/list","id":1}'

# Test specific tool
curl -X POST http://localhost:8002/part1/ \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc":"2.0",
    "method":"tools/call",
    "params":{
      "name":"get_mes_production_data",
      "arguments":{"line_id":"LINE-01"}
    },
    "id":1
  }'
```

### Test Through ngrok
```bash
curl -X POST https://your-ngrok-url.ngrok-free.app/test123/part1/ \
  -H "Content-Type: application/json" \
  -H "ngrok-skip-browser-warning: true" \
  -d '{}'
```

## Performance

- **Success Rate**: 98.44% (568/577 tool calls successful)
- **Test Coverage**: 112 test cases covering all 20 tools
- **Response Time**: < 2 seconds for most operations
- **Architecture**: Async-based with proper session management

## Troubleshooting

See [TROUBLESHOOTING_COPILOT.md](./TROUBLESHOOTING_COPILOT.md) for common issues and solutions.

## Documentation

- [COPILOT_SETUP.md](./COPILOT_SETUP.md) - Detailed setup instructions
- [DUAL_SERVER_README.md](./DUAL_SERVER_README.md) - Technical architecture details
- [NGROK_COPILOT_FIX.md](./NGROK_COPILOT_FIX.md) - ngrok warning page solutions
- [TUNNELING_ALTERNATIVES.md](./TUNNELING_ALTERNATIVES.md) - Alternative tunnel options

## Requirements

- Python 3.11+
- MCP SDK 1.1.0+
- FastAPI
- ngrok or alternative tunneling solution

## Deploy

Docker

```
docker build . -t tlkprodregistry.azurecr.io/internal-manufacturing-mock-tool:latest -t tlkprodregistry.azurecr.io/internal-manufacturing-mock-tool:main-0.0.5
```

run locally

```
docker run -p 8080:8080 tlkprodregistry.azurecr.io/internal-manufacturing-mock-tool:latest
```

Push docker image:

```bash
az login
az acr login --name tlkprodregistry
docker push tlkprodregistry.azurecr.io/internal-manufacturing-mock-tool:latest
docker push tlkprodregistry.azurecr.io/internal-manufacturing-mock-tool:main-0.0.5
```

Deploy to kubernetes:

```bash
ktl cloud deploy ./ops/prod/production-external-mock-mcp.aspec.groovy
```
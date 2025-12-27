# Feature: Split MCP Server into Multiple Endpoints

**Status:** Complete

## Requirements
* Split the existing MCP server in external_teleco_agent into three endpoints:
  - `/mcp-all` - returns all tools (original functionality)
  - `/mcp1` - returns first 12 tools only
  - `/mcp2` - returns remaining tools (after first 12)
* Keep same implementation for `list_tools` and `call_tool` functions
* Implement proxy pattern with filtration for tool listing using runtime array slicing
* All endpoints should share the same tool execution logic
* Tool filtering should be done at runtime by slicing the complete tools array:
  - `/mcp-all`: returns `tools[:]` (all tools)
  - `/mcp1`: returns `tools[:12]` (first 12 tools)
  - `/mcp2`: returns `tools[12:]` (remaining tools after first 12)
* Modify integration tests to use `/mcp-all` endpoint
* Maintain backward compatibility for existing functionality
* Consider security implications - all endpoints should use same authentication
* Design clean API structure that could be extended for more splits if needed

## Relevant Source Code

### Core Files
- `external_teleco_agent/src/app.py` - Main MCP server implementation with 15 tools defined
- `external_teleco_agent/src/main.py` - FastAPI server startup and configuration
- `external_teleco_agent/tests/test_integration.py` - Integration tests that currently use `/mcp/` endpoint

### Key Components
- `@mcp_server.list_tools()` function at line 534 - Returns all 15 tools currently
- `@mcp_server.call_tool()` function at line 507 - Handles tool execution for all tools  
- `handle_streamable_http()` function at line 942 - Manages MCP protocol
- `app.mount("/mcp", handle_streamable_http)` at line 975 - Current endpoint mounting
- `StreamableHTTPSessionManager` at line 933 - Session management

### Current Tool List (15 tools total)
**First 12 tools (for /mcp1):**
1. Check_Port_Eligibility
2. Get_Billing_CurrentInvoice  
3. Query_Usage_DataMetrics
4. Initiate_Callback_Request
5. Check_Account_Eligibility
6. Get_Catalog_AddOns
7. Update_Account_Services
8. Get_Device_Status
9. Query_Network_Coverage
10. Execute_Network_Diagnostics
11. Query_Store_Locations
12. Create_Appointment_Booking

**Remaining 3 tools (for /mcp2):**
13. Generate_eSIM_Profile
14. Query_Order_Status
15. Schedule_Service_Change

### Test Integration
- `external_teleco_agent/tests/test_integration.py` line 15 - MCP_ENDPOINT currently points to `/mcp/`

## Implementation Tasks
- [x] Analyze current MCP server structure in external_teleco_agent
- [x] Identify all tools currently available
- [x] Design proxy/filter mechanism for tool lists
- [x] Implement `/mcp-all` endpoint (rename existing `/mcp/`)
- [x] Implement `/mcp1` endpoint with first 12 tools filter
- [x] Implement `/mcp2` endpoint with remaining tools filter
- [x] Update test_integration.py to use `/mcp-all`
- [x] Test all three endpoints individually
- [x] Verify tool execution works correctly across all endpoints
- [x] Update any documentation or configuration files

## Implementation Summary

Successfully implemented the MCP server split using a simplified single-server approach with path-based filtering:

### Architecture
- **Single MCP Server**: Uses one `mcp_server` instance instead of multiple servers to avoid session conflicts
- **Path-Based Filtering**: The `list_tools()` function detects the request URL path and returns filtered tool lists:
  - `/mcp-all`: Returns all 15 tools (`get_all_tools()`)  
  - `/mcp1`: Returns first 12 tools (`get_all_tools()[:12]`)
  - `/mcp2`: Returns remaining 3 tools (`get_all_tools()[12:]`)
- **Shared Logic**: All endpoints use the same `call_tool()` implementation for tool execution
- **Single Session Manager**: Uses one `StreamableHTTPSessionManager` mounted at all three endpoints

### Key Files Modified
- `external_teleco_agent/src/app.py`: 
  - Created `get_all_tools()` master function
  - Added path detection in `list_tools()` for runtime array slicing
  - Unified `call_tool()` function for all endpoints
  - Mount all three endpoints: `/mcp-all`, `/mcp1`, `/mcp2`
- `external_teleco_agent/tests/test_integration.py`: 
  - Updated `MCP_ENDPOINT` to use `/mcp-all/`

### Tool Distribution
- **First 12 tools** (`/mcp1`): Check_Port_Eligibility through Create_Appointment_Booking
- **Remaining 3 tools** (`/mcp2`): Generate_eSIM_Profile, Query_Order_Status, Schedule_Service_Change  
- **All 15 tools** (`/mcp-all`): Complete tool set

### Benefits
- **Clean Architecture**: Runtime array slicing avoids code duplication
- **Easy Maintenance**: Adding tools automatically adjusts the split
- **Shared Business Logic**: Same validation and response logic across all endpoints
- **Backward Compatible**: `/mcp-all` provides complete functionality 
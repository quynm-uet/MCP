"""Integration tests for MCP protocol endpoints.

Tests MCP-specific functionality:
- list_tools
- call_tool
- Sandbox-specific MCP tools (__init_sandbox, __get_sandbox_state, __get_run_results)
"""

import json
from typing import Any, Dict, Optional

import pytest


def parse_sse_response(response_text: str) -> Optional[Dict[str, Any]]:
    """Parse Server-Sent Events (SSE) response and extract JSON-RPC data.
    
    Args:
        response_text: Raw SSE response text
        
    Returns:
        Parsed JSON-RPC response dict, or None if not found
    """
    lines = response_text.strip().split('\n')
    
    for line in lines:
        if line.startswith('data: '):
            json_data = line[6:]  # Remove "data: " prefix
            try:
                return json.loads(json_data)
            except json.JSONDecodeError:
                continue
    
    return None


class TestMCPListTools:
    """Test the MCP list_tools endpoint."""
    
    def test_list_tools_returns_tool_definitions(self, sync_client):
        """Test that list_tools returns proper tool definitions."""
        # MCP protocol request
        request_data = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/list",
        }
        
        response = sync_client.post(
            "/external-retail-v3/mcp",
            json=request_data,
            headers={
                "content-type": "application/json",
                "accept": "application/json, text/event-stream"
            }
        )
        
        assert response.status_code == 200
        
        # Parse SSE response
        data = parse_sse_response(response.text)
        assert data is not None, "Failed to parse SSE response"
        
        # Extract tools from result
        assert "result" in data, "No result in response"
        assert "tools" in data["result"], "No tools in result"
        tools_result = data["result"]["tools"]
        
        assert tools_result is not None, "No tools found in response"
        assert isinstance(tools_result, list)
        assert len(tools_result) > 0
        
        # Verify tool structure
        for tool in tools_result:
            assert "name" in tool
            assert "description" in tool
            assert "inputSchema" in tool
            assert isinstance(tool["name"], str)
            assert isinstance(tool["description"], str)
            assert isinstance(tool["inputSchema"], dict)
        
        # Check for some expected tools from external_retail_server_v3
        tool_names = [t["name"] for t in tools_result]
        
        # Should have various tools from different toolsets
        # Check for at least a few known tools
        assert any("order" in name.lower() for name in tool_names), "No order-related tools found"
        
        # If sandbox tools are enabled, should have sandbox tools
        assert "__init_sandbox" in tool_names
        assert "__get_sandbox_state" in tool_names
        assert "__get_run_results" in tool_names


class TestMCPCallTool:
    """Test the MCP call_tool endpoint."""
    
    def test_call_tool_basic(self, sync_client):
        """Test calling a basic tool via MCP protocol."""
        # First, we need to set up a conversation context
        # MCP uses headers for conversation ID
        
        request_data = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "oms_get_order",
                "arguments": {
                    "order_id": "ORD-1-000001"
                }
            }
        }
        
        response = sync_client.post(
            "/external-retail-v3/mcp",
            json=request_data,
            headers={
                "content-type": "application/json",
                "accept": "application/json, text/event-stream",
                "x-ms-client-session-id": "test-conversation-001"
            }
        )
        
        assert response.status_code == 200
        
        # Parse SSE response
        data = parse_sse_response(response.text)
        assert data is not None, "Failed to parse SSE response"
        assert "result" in data, "No result in response"
        
        result = data["result"]
        # Result should be a list with content
        assert "content" in result or isinstance(result, list)
    
    def test_call_tool_with_invalid_tool_name(self, sync_client):
        """Test calling a non-existent tool returns error."""
        request_data = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "nonexistent_tool",
                "arguments": {}
            }
        }
        
        response = sync_client.post(
            "/external-retail-v3/mcp",
            json=request_data,
            headers={
                "content-type": "application/json",
                "accept": "application/json, text/event-stream",
                "x-ms-client-session-id": "test-conversation-002"
            }
        )
        
        assert response.status_code == 200  # MCP returns 200 even for errors
        
        # Parse SSE response
        data = parse_sse_response(response.text)
        assert data is not None, "Failed to parse SSE response"
        
        # MCP returns errors as result with isError: true
        assert "result" in data, "No result in response"
        result = data["result"]
        assert "isError" in result, "Expected isError flag"
        assert result["isError"] is True, "Expected isError to be True"


class TestMCPSandboxTools:
    """Test MCP sandbox-specific tools."""
    
    def test_init_sandbox_via_mcp(self, sync_client):
        """Test __init_sandbox MCP tool."""
        import uuid
        
        request_data = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "__init_sandbox",
                "arguments": {
                    "data_patch": {},
                    "golden_test_case": {},
                    "return_golden": False
                }
            }
        }
        
        # Use unique conversation ID to avoid conflicts
        conversation_id = f"test-mcp-sandbox-{uuid.uuid4().hex[:8]}"
        
        response = sync_client.post(
            "/external-retail-v3/mcp",
            json=request_data,
            headers={
                "content-type": "application/json",
                "accept": "application/json, text/event-stream",
                "x-ms-client-session-id": conversation_id
            }
        )
        
        assert response.status_code == 200
        
        # Parse SSE response
        data = parse_sse_response(response.text)
        assert data is not None, "Failed to parse SSE response"
        assert "result" in data, "No result in response"
        
        result = data["result"]
        # Result should contain sandbox state
        assert "content" in result and len(result["content"]) > 0, "No content in result"
        
        text_content = result["content"][0].get("text", "")
        assert text_content, "No text content in response"
        
        # Check if it's an error response
        if result.get("isError"):
            # If error, just verify we got an error message
            assert "error" in text_content.lower() or "cannot" in text_content.lower()
        else:
            # If success, parse JSON and verify structure
            sandbox_data = json.loads(text_content)
            assert "db" in sandbox_data
            assert "database_hash" in sandbox_data
            # Just verify we got a valid database state back
            assert isinstance(sandbox_data["db"], dict)
    
    def test_get_sandbox_state_via_mcp(self, sync_client):
        """Test __get_sandbox_state MCP tool."""
        import uuid
        
        # First init a sandbox
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "__init_sandbox",
                "arguments": {
                    "data_patch": {},
                    "golden_test_case": {},
                    "return_golden": False
                }
            }
        }
        
        # Use unique conversation ID
        conversation_id = f"test-mcp-sandbox-{uuid.uuid4().hex[:8]}"
        
        sync_client.post(
            "/external-retail-v3/mcp",
            json=init_request,
            headers={
                "content-type": "application/json",
                "accept": "application/json, text/event-stream",
                "x-ms-client-session-id": conversation_id
            }
        )
        
        # Now get state
        get_state_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "__get_sandbox_state",
                "arguments": {}
            }
        }
        
        response = sync_client.post(
            "/external-retail-v3/mcp",
            json=get_state_request,
            headers={
                "content-type": "application/json",
                "accept": "application/json, text/event-stream",
                "x-ms-client-session-id": conversation_id
            }
        )
        
        assert response.status_code == 200
        
        # Parse SSE response
        data = parse_sse_response(response.text)
        assert data is not None, "Failed to parse SSE response"
        assert "result" in data, "No result in response"
        
        result = data["result"]
        assert "content" in result and len(result["content"]) > 0, "No content in result"
        
        text_content = result["content"][0].get("text", "")
        assert text_content, "No text content in response"
        
        state_data = json.loads(text_content)
        assert "db" in state_data
        assert "database_hash" in state_data

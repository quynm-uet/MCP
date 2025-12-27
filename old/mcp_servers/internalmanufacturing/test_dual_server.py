#!/usr/bin/env python3
"""
Test script for the Manufacturing MCP Dual Server
Tests both part1 and part2 endpoints with SSE format
"""

import asyncio
import json
import httpx
import sys
from typing import Dict, Any


async def send_sse_request(url: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Send a request expecting SSE response."""
    headers = {
        "Content-Type": "application/json",
        "Accept": "text/event-stream"
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(url, json=payload, headers=headers)
        
        if response.status_code != 200:
            return {"error": f"HTTP {response.status_code}: {response.text}"}
        
        # Parse SSE response
        for line in response.text.strip().split('\n'):
            if line.startswith('data: '):
                data = line[6:]  # Remove 'data: ' prefix
                return json.loads(data)
        
        return {"error": "No data in SSE response"}


async def test_part1():
    """Test Part 1 endpoints."""
    print("\n=== Testing Part 1 ===")
    base_url = "http://localhost:8080/part1/"
    
    # Test initialize
    print("\n1. Testing initialize...")
    response = await send_sse_request(base_url, {
        "jsonrpc": "2.0",
        "method": "initialize",
        "params": {},
        "id": 1
    })
    print(f"Response: {json.dumps(response, indent=2)}")
    
    # Test tools/list
    print("\n2. Testing tools/list...")
    response = await send_sse_request(base_url, {
        "jsonrpc": "2.0",
        "method": "tools/list",
        "params": {},
        "id": 2
    })
    print(f"Found {len(response.get('result', {}).get('tools', []))} tools")
    
    # Test a tool call
    print("\n3. Testing tool call (get_mes_production_data)...")
    response = await send_sse_request(base_url, {
        "jsonrpc": "2.0",
        "method": "tools/call",
        "params": {
            "name": "get_mes_production_data",
            "arguments": {
                "line_id": "LINE-01",
                "timeframe": "current",
                "metrics": ["oee", "availability", "performance"]
            }
        },
        "id": 3
    })
    print(f"Response: {json.dumps(response, indent=2)[:500]}...")


async def test_part2():
    """Test Part 2 endpoints."""
    print("\n=== Testing Part 2 ===")
    base_url = "http://localhost:8080/part2/"
    
    # Test initialize
    print("\n1. Testing initialize...")
    response = await send_sse_request(base_url, {
        "jsonrpc": "2.0",
        "method": "initialize",
        "params": {},
        "id": 1
    })
    print(f"Response: {json.dumps(response, indent=2)}")
    
    # Test tools/list
    print("\n2. Testing tools/list...")
    response = await send_sse_request(base_url, {
        "jsonrpc": "2.0",
        "method": "tools/list",
        "params": {},
        "id": 2
    })
    print(f"Found {len(response.get('result', {}).get('tools', []))} tools")
    
    # Test a tool call
    print("\n3. Testing tool call (query_wms_inventory)...")
    response = await send_sse_request(base_url, {
        "jsonrpc": "2.0",
        "method": "tools/call",
        "params": {
            "name": "query_wms_inventory",
            "arguments": {
                "query_type": "stock_levels",
                "location": "W01"
            }
        },
        "id": 3
    })
    print(f"Response: {json.dumps(response, indent=2)[:500]}...")


async def test_health_endpoints():
    """Test health check endpoints."""
    print("\n=== Testing Health Endpoints ===")
    
    async with httpx.AsyncClient() as client:
        # Test root endpoint
        print("\n1. Testing root endpoint...")
        response = await client.get("http://localhost:8080/")
        print(f"Root response: {json.dumps(response.json(), indent=2)}")
        
        # Test health endpoint
        print("\n2. Testing health endpoint...")
        response = await client.get("http://localhost:8080/health")
        print(f"Health response: {json.dumps(response.json(), indent=2)}")


async def main():
    """Run all tests."""
    print("Manufacturing MCP Dual Server Test Suite")
    print("======================================")
    
    try:
        await test_health_endpoints()
        await test_part1()
        await test_part2()
        print("\n✅ All tests completed!")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
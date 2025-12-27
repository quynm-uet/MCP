#!/usr/bin/env python3
"""
Simple runner script for Manufacturing MCP Server Part 1
"""

import os
import sys

# Add the project root to Python path
sys.path.insert(0, '/app')

# Set environment variables that uvicorn will use (only if not already set)
os.environ.setdefault('UVICORN_HOST', '0.0.0.0')
os.environ.setdefault('UVICORN_PORT', '8000')

# Import and run the server
try:
    from manufacturing_mcp_sdk.server_part1 import mcp
    
    port = os.environ.get('UVICORN_PORT', '8000')
    print(f"Starting Manufacturing MCP Server Part 1 on port {port}")
    print("Using FastMCP with streamable-http transport")
    
    # Run the FastMCP server with streamable-http transport
    mcp.run(transport="streamable-http")
except Exception as e:
    print(f"Error starting server: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1) 
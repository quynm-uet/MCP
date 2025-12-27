#!/bin/bash

# Manufacturing MCP Dual Server Startup Script
echo "Starting Manufacturing MCP Dual Server..."

# Set environment variables
export MCP_HOST=${MCP_HOST:-"0.0.0.0"}
export MCP_PORT=${MCP_PORT:-"8080"}

# Stop any existing server
echo "Stopping any existing server instances..."
pkill -f "dual_server.py" || true
sleep 2

# Start the dual server
echo "Starting dual server on $MCP_HOST:$MCP_PORT"
echo "Part 1 endpoint: http://$MCP_HOST:$MCP_PORT/part1/"
echo "Part 2 endpoint: http://$MCP_HOST:$MCP_PORT/part2/"
echo ""

# Run the server
python3 dual_server.py
#!/bin/bash

# Script to start external_retail_server_v3 in background for Codespaces

# STANDARD PREAMBLE: BEGIN (do not edit)

set -euo pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
source "${SCRIPT_DIR}/../common.sh"

# STANDARD PREAMBLE: END (do not edit)

# Configuration
SERVER_PATH="${REPO_DIR}/mcp_servers/external_retail_server_v3"
DEFAULT_PORT=8080
LOG_FILE="/tmp/external_retail_server.log"
PID_FILE="/tmp/external_retail_server.pid"

# Function to check if server is already running
is_server_running() {
    if [ -f "$PID_FILE" ]; then
        local pid=$(cat "$PID_FILE")
        if ps -p "$pid" > /dev/null 2>&1; then
            return 0
        fi
    fi
    return 1
}

# Function to stop existing server
stop_server() {
    if [ -f "$PID_FILE" ]; then
        local pid=$(cat "$PID_FILE")
        if ps -p "$pid" > /dev/null 2>&1; then
            print_info "Stopping existing server (PID: $pid)..."
            kill "$pid" 2>/dev/null || true
            sleep 2
        fi
        rm -f "$PID_FILE"
    fi
}

# Function to start server
start_server() {
    local port="${1:-$DEFAULT_PORT}"
    
    print_header "🚀 Starting external_retail_server_v3"
    print_separator
    
    # Stop any existing server
    if is_server_running; then
        print_info "Server already running, restarting..."
        stop_server
    fi
    
    # Set environment variables
    export JWT_SECRET_KEY="${JWT_SECRET_KEY:-dev-secret-key}"
    export PORT="$port"
    export HOST="0.0.0.0"
    
    # Navigate to server directory
    cd "$SERVER_PATH" || {
        print_error "Failed to change to server directory: $SERVER_PATH"
        return 1
    }
    
    # Install dependencies if needed
    if [ ! -f "uv.lock" ] || [ "pyproject.toml" -nt "uv.lock" ]; then
        print_info "Installing/updating dependencies..."
        uv sync --quiet || {
            print_error "Failed to install dependencies"
            return 1
        }
    fi
    
    # Start server in background
    print_info "Starting server on port $port..."
    nohup uv run external-retail-server-v3 > "$LOG_FILE" 2>&1 &
    local pid=$!
    echo $pid > "$PID_FILE"
    
    # Wait for server to start
    print_info "Waiting for server to start..."
    local max_attempts=30
    local attempt=0
    
    while [ $attempt -lt $max_attempts ]; do
        if curl -s "http://localhost:$port/health" > /dev/null 2>&1; then
            print_success "Server started successfully!"
            break
        fi
        sleep 1
        attempt=$((attempt + 1))
    done
    
    if [ $attempt -eq $max_attempts ]; then
        print_error "Server failed to start within timeout"
        print_info "Check logs at: $LOG_FILE"
        return 1
    fi
    
    print_separator
    print_success "✅ Server is running!"
    print_info "📍 Local URL: http://localhost:$port"
    print_info "🏥 Health check: http://localhost:$port/health"
    print_info "📊 API docs: http://localhost:$port/docs"
    print_info "📝 Logs: $LOG_FILE"
    print_info "🔢 PID: $pid (stored in $PID_FILE)"
    
    # If running in Codespaces, display the public URL
    if [ -n "${CODESPACE_NAME:-}" ]; then
        print_separator
        print_info "🌐 Codespaces Public URL:"
        print_success "   https://${CODESPACE_NAME}-${port}.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}"
        print_info ""
        print_info "   Health: https://${CODESPACE_NAME}-${port}.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}/health"
        print_info "   Docs:   https://${CODESPACE_NAME}-${port}.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}/docs"
    fi
    
    print_separator
    print_info "To stop the server: kill $pid"
    print_info "To view logs: tail -f $LOG_FILE"
    print_separator
}

# Main script logic
main() {
    local port="${1:-$DEFAULT_PORT}"
    
    # Validate port is numeric
    if ! [[ "$port" =~ ^[0-9]+$ ]]; then
        print_error "Port must be a number, got: $port"
        exit 1
    fi
    
    start_server "$port"
}

# Handle script interruption
cleanup() {
    print_info "Shutting down..."
    exit 0
}

trap cleanup SIGINT SIGTERM

# Run main function
main "$@"


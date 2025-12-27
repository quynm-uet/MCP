#!/bin/bash

# Script to manage external_retail_server_v3 (start, stop, restart, status)

# STANDARD PREAMBLE: BEGIN (do not edit)

set -euo pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
source "${SCRIPT_DIR}/../common.sh"

# STANDARD PREAMBLE: END (do not edit)

# Configuration
DEFAULT_PORT=8080
LOG_FILE="/tmp/external_retail_server.log"
PID_FILE="/tmp/external_retail_server.pid"

# Function to check if server is running
is_server_running() {
    if [ -f "$PID_FILE" ]; then
        local pid=$(cat "$PID_FILE")
        if ps -p "$pid" > /dev/null 2>&1; then
            return 0
        fi
    fi
    return 1
}

# Function to get server status
server_status() {
    print_header "📊 Server Status"
    print_separator
    
    if is_server_running; then
        local pid=$(cat "$PID_FILE")
        print_success "✅ Server is running (PID: $pid)"
        
        local port="${PORT:-$DEFAULT_PORT}"
        print_info "📍 Local URL: http://localhost:$port"
        
        if [ -n "${CODESPACE_NAME:-}" ]; then
            print_info "🌐 Public URL: https://${CODESPACE_NAME}-${port}.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}"
        fi
        
        print_info "📝 Logs: $LOG_FILE"
        
        # Check if server responds
        if curl -s "http://localhost:$port/health" > /dev/null 2>&1; then
            print_success "🏥 Health check: OK"
        else
            print_warning "⚠️  Health check: FAILED (server not responding)"
        fi
    else
        print_info "❌ Server is not running"
        if [ -f "$LOG_FILE" ]; then
            print_info "📝 Last logs at: $LOG_FILE"
        fi
    fi
    print_separator
}

# Function to stop server
server_stop() {
    print_header "🛑 Stopping Server"
    print_separator
    
    if ! is_server_running; then
        print_info "Server is not running"
        rm -f "$PID_FILE"
        return 0
    fi
    
    local pid=$(cat "$PID_FILE")
    print_info "Stopping server (PID: $pid)..."
    
    kill "$pid" 2>/dev/null || {
        print_warning "Failed to kill process $pid (may have already stopped)"
        rm -f "$PID_FILE"
        return 0
    }
    
    # Wait for process to stop
    local attempts=0
    while ps -p "$pid" > /dev/null 2>&1 && [ $attempts -lt 10 ]; do
        sleep 1
        attempts=$((attempts + 1))
    done
    
    if ps -p "$pid" > /dev/null 2>&1; then
        print_warning "Process did not stop gracefully, forcing..."
        kill -9 "$pid" 2>/dev/null || true
    fi
    
    rm -f "$PID_FILE"
    print_success "✅ Server stopped"
    print_separator
}

# Function to start server
server_start() {
    print_header "🚀 Starting Server"
    print_separator
    
    if is_server_running; then
        print_warning "Server is already running"
        server_status
        return 0
    fi
    
    "${SCRIPT_DIR}/../start_server_background.sh" "$@"
}

# Function to restart server
server_restart() {
    print_header "🔄 Restarting Server"
    print_separator
    
    server_stop
    sleep 2
    server_start "$@"
}

# Function to show logs
server_logs() {
    if [ ! -f "$LOG_FILE" ]; then
        print_error "Log file not found: $LOG_FILE"
        return 1
    fi
    
    print_header "📝 Server Logs"
    print_separator
    
    if [ "${1:-}" = "follow" ] || [ "${1:-}" = "-f" ]; then
        print_info "Following logs (Ctrl+C to stop)..."
        print_separator
        tail -f "$LOG_FILE"
    else
        local lines="${1:-50}"
        print_info "Last $lines lines:"
        print_separator
        tail -n "$lines" "$LOG_FILE"
    fi
}

# Function to show help
show_help() {
    cat << EOF
Usage: $0 <command> [options]

Commands:
    start [port]     Start the server (default port: $DEFAULT_PORT)
    stop             Stop the server
    restart [port]   Restart the server
    status           Show server status
    logs [lines]     Show last N lines of logs (default: 50)
    logs follow      Follow logs in real-time
    help             Show this help message

Examples:
    $0 start         # Start server on default port
    $0 start 9090    # Start server on port 9090
    $0 stop          # Stop the server
    $0 restart       # Restart server
    $0 status        # Check if server is running
    $0 logs          # Show last 50 lines of logs
    $0 logs 100      # Show last 100 lines
    $0 logs follow   # Follow logs in real-time

Environment Variables:
    PORT             Default port (default: $DEFAULT_PORT)
    JWT_SECRET_KEY   JWT secret for authentication

EOF
}

# Main script logic
main() {
    local command="${1:-help}"
    shift || true
    
    case "$command" in
        start)
            server_start "$@"
            ;;
        stop)
            server_stop
            ;;
        restart)
            server_restart "$@"
            ;;
        status)
            server_status
            ;;
        logs)
            server_logs "$@"
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            print_error "Unknown command: $command"
            echo ""
            show_help
            exit 1
            ;;
    esac
}

# Run main function
main "$@"


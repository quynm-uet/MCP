#!/bin/bash

# STANDARD PREAMBLE: BEGIN (do not edit)
set -euo pipefail
# STANDARD PREAMBLE: END (do not edit)

# Import common functions
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/common.sh"

# Default configuration
DEFAULT_PORT=8080
DEFAULT_HOST="0.0.0.0"
DEFAULT_SERVER_RELATIVE_PATH="mcp_servers/external_retail_server_v3"

# Function to show help
show_help() {
    show_help_header "run-server.sh" "Start MCP mock tool server"
    
    echo "Usage:"
    echo "  $0"
    echo "  $0 [port]"
    echo ""
    echo "Arguments:"
    echo "  port           Optional. Port to run server on (default: $DEFAULT_PORT)."
    echo ""
    echo "Environment Variables:"
    echo "  PORT           Override default port (same as port argument)"
    echo "  HOST           Host to bind to (default: $DEFAULT_HOST)"
    echo "  JWT_SECRET_KEY Set JWT secret key (default: 'dev-secret-key')"
    echo ""
    echo "Examples:"
    echo "  $0"
    echo "  $0 9090"
    echo "  PORT=9090 $0"
    echo ""
}

# Function to validate server directory
validate_server_directory() {
    local server_path="$1"
    
    if [ ! -d "$server_path" ]; then
        print_error "Server directory '$server_path' does not exist"
        return 1
    fi
    
    if [ ! -f "$server_path/pyproject.toml" ]; then
        print_error "No pyproject.toml found in '$server_path'"
        return 1
    fi
    
    if [ ! -d "$server_path/src" ]; then
        print_error "No src directory found in '$server_path'"
        return 1
    fi
    
    return 0
}

# Function to get package name from pyproject.toml
get_package_name() {
    local server_path="$1"
    local pyproject_file="$server_path/pyproject.toml"
    
    # Try to use toml_get function from common.sh
    if type toml_get >/dev/null 2>&1; then
        toml_get "$pyproject_file" "project.name" 2>/dev/null || echo ""
    else
        # Fallback: grep for name in pyproject.toml
        grep -E '^name\s*=' "$pyproject_file" | head -1 | sed 's/.*=\s*["\x27]\([^"\x27]*\)["\x27].*/\1/' || echo ""
    fi
}

# Function to start server
start_server() {
    local server_path="$1"
    local port="$2"
    local host="${HOST:-$DEFAULT_HOST}"
    
    print_header "🚀 Starting MCP Mock Tool Server"
    print_separator
    
    print_info "Server path: $server_path"
    print_info "Host: $host"
    print_info "Port: $port"
    
    # Get package name
    local package_name=$(get_package_name "$server_path")
    if [ -z "$package_name" ]; then
        print_error "Could not determine package name from pyproject.toml"
        return 1
    fi
    
    print_info "Package: $package_name"
    print_separator
    
    # Set environment variables
    export JWT_SECRET_KEY="${JWT_SECRET_KEY:-dev-secret-key}"
    export PORT="$port"
    export HOST="$host"
    
    print_info "Environment variables set:"
    print_info "  JWT_SECRET_KEY=***"
    print_info "  PORT=$PORT"
    print_info "  HOST=$HOST"
    print_separator
    
    # Change to server directory
    print_info "Changing to server directory..."
    cd "$server_path" || {
        print_error "Failed to change to server directory"
        return 1
    }
    
    # Check if uv is available
    if ! check_command "uv"; then
        print_error "uv is required but not found. Please install it first."
        return 1
    fi
    
    # Install dependencies if needed
    if [ ! -f "uv.lock" ] || [ "pyproject.toml" -nt "uv.lock" ]; then
        print_info "Installing/updating dependencies..."
        uv sync || {
            print_error "Failed to install dependencies"
            return 1
        }
    fi
    
    print_success "Starting server..."
    print_info "Press Ctrl+C to stop the server"
    print_separator
    
    # Run the server
    exec uv run "$package_name"
}

# Main script logic
main() {
    # Check for help flag (any position)
    local arg
    for arg in "$@"; do
        if [[ "$arg" == "-h" ]] || [[ "$arg" == "--help" ]]; then
            show_help
            exit 0
        fi
    done
    
    # Parse arguments
    local port="${PORT:-$DEFAULT_PORT}"
    if [[ "$#" -eq 1 ]]; then
        if [[ "$1" =~ ^[0-9]+$ ]]; then
            port="$1"
        else
            print_error "Only a port argument is supported. For help, use: $0 --help"
            exit 1
        fi
    elif [[ "$#" -gt 1 ]]; then
        print_error "Too many arguments. Only an optional port is supported. For help, use: $0 --help"
        exit 1
    fi
    
    # Validate port is numeric
    if ! [[ "$port" =~ ^[0-9]+$ ]]; then
        print_error "Port must be a number, got: $port"
        exit 1
    fi
    
    # Validate port range
    if [ "$port" -lt 1024 ] || [ "$port" -gt 65535 ]; then
        print_error "Port must be between 1024 and 65535, got: $port"
        exit 1
    fi
    
    local repo_root="${REPO_DIR:-$(cd "${SCRIPT_DIR}/.." && pwd)}"
    local server_path="${repo_root}/${DEFAULT_SERVER_RELATIVE_PATH}"

    # Validate server directory
    if ! validate_server_directory "$server_path"; then
        exit 1
    fi
    
    # Start the server
    start_server "$server_path" "$port"
}

# Handle script interruption
cleanup() {
    print_info "Shutting down server..."
    exit 0
}

trap cleanup SIGINT SIGTERM

# Run main function
main "$@"

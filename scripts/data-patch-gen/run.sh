#!/bin/bash

# Import common functions
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/../common.sh"

# Configuration
SERVER_PATH="${REPO_DIR}/mcp_servers/external_retail_server"
DEFAULT_PORT=8080
API_ENDPOINT="/external-retail-v2/sandbox/generate_data_patch"
QUERY_FILE="${SCRIPT_DIR}/query.txt"
OUTPUT_FILE="${SCRIPT_DIR}/output.json"
MAX_WAIT_TIME=30  # seconds to wait for server to start
PID_FILE="/tmp/data-patch-gen-server.pid"

# Function to show help
show_help() {
    show_help_header "data-patch-gen/run.sh" "Generate data patch using external_retail_server"
    
    echo "Usage:"
    echo "  $0 [options]"
    echo ""
    echo "Options:"
    echo "  -p, --port PORT       Port to run server on (default: $DEFAULT_PORT)"
    echo "  -q, --query-file FILE Query file to use (default: $QUERY_FILE)"
    echo "  -o, --output FILE     Output file for data patch (default: $OUTPUT_FILE)"
    echo "  -h, --help            Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0"
    echo "  $0 --port 9090"
    echo "  $0 --query-file custom_query.txt --output result.json"
    echo ""
}

# Function to wait for server to be ready
wait_for_server() {
    local host="$1"
    local port="$2"
    local max_wait="$3"
    
    print_info "Waiting for server to be ready..."
    local elapsed=0
    while [ $elapsed -lt $max_wait ]; do
        if curl -s "http://${host}:${port}/health" > /dev/null 2>&1; then
            print_success "Server is ready!"
            return 0
        fi
        sleep 1
        elapsed=$((elapsed + 1))
        if [ $((elapsed % 5)) -eq 0 ]; then
            print_info "Still waiting... (${elapsed}s)"
        fi
    done
    
    print_error "Server failed to start within ${max_wait} seconds"
    return 1
}

# Function to start server in background
start_server() {
    local port="$1"
    local host="localhost"
    
    print_header "🚀 Starting external_retail_server"
    print_separator
    
    # Check if server is already running
    if [ -f "$PID_FILE" ]; then
        local old_pid=$(cat "$PID_FILE")
        if kill -0 "$old_pid" 2>/dev/null; then
            print_warning "Server is already running (PID: $old_pid)"
            return 0
        else
            rm -f "$PID_FILE"
        fi
    fi
    
    # Set environment variables
    export JWT_SECRET_KEY="${JWT_SECRET_KEY:-dev-secret-key}"
    export PORT="$port"
    export HOST="$host"
    
    # Check required environment variables for data generation
    if [ -z "$ANTHROPIC_API_KEY" ] && [ -z "$OPENAI_API_KEY" ]; then
        print_error "Either ANTHROPIC_API_KEY or OPENAI_API_KEY must be set for data generation"
        print_info "Set one of these environment variables before running this script:"
        print_info "  export ANTHROPIC_API_KEY='your-key-here'"
        print_info "  export OPENAI_API_KEY='your-key-here'"
        exit 1
    fi
    
    print_info "Server path: $SERVER_PATH"
    print_info "Host: $host"
    print_info "Port: $port"
    print_separator
    
    # Change to server directory
    cd "$SERVER_PATH" || {
        print_error "Failed to change to server directory"
        return 1
    }
    
    # Install dependencies if needed
    if [ ! -f "uv.lock" ] || [ "pyproject.toml" -nt "uv.lock" ]; then
        print_info "Installing/updating dependencies..."
        uv sync || {
            print_error "Failed to install dependencies"
            return 1
        }
    fi
    
    # Start server in background
    print_info "Starting server in background..."
    nohup uv run external_retail_server > /tmp/data-patch-gen-server.log 2>&1 &
    local server_pid=$!
    echo "$server_pid" > "$PID_FILE"
    
    print_success "Server started (PID: $server_pid)"
    print_info "Server logs: /tmp/data-patch-gen-server.log"
    
    # Wait for server to be ready
    if ! wait_for_server "$host" "$port" "$MAX_WAIT_TIME"; then
        print_error "Server failed to start. Check logs at /tmp/data-patch-gen-server.log"
        stop_server
        return 1
    fi
    
    return 0
}

# Function to stop server
stop_server() {
    if [ -f "$PID_FILE" ]; then
        local pid=$(cat "$PID_FILE")
        if kill -0 "$pid" 2>/dev/null; then
            print_info "Stopping server (PID: $pid)..."
            kill "$pid" 2>/dev/null
            sleep 2
            if kill -0 "$pid" 2>/dev/null; then
                print_warning "Server didn't stop gracefully, forcing..."
                kill -9 "$pid" 2>/dev/null
            fi
            print_success "Server stopped"
        fi
        rm -f "$PID_FILE"
    fi
}

# Function to generate data patch
generate_data_patch() {
    local port="$1"
    local query_file="$2"
    local output_file="$3"
    
    print_header "📝 Generating Data Patch"
    print_separator
    
    # Check if query file exists
    if [ ! -f "$query_file" ]; then
        print_error "Query file not found: $query_file"
        return 1
    fi
    
    # Read query from file
    local query=$(cat "$query_file")
    print_info "Query file: $query_file"
    print_info "Query content:"
    echo "  $query"
    print_separator
    
    # Prepare JSON payload
    local json_payload=$(jq -n --arg query "$query" '{query: $query}')
    
    # Make API request
    print_info "Making request to http://localhost:${port}${API_ENDPOINT}..."
    local response=$(curl -s -w "\n%{http_code}" -X POST \
        -H "Content-Type: application/json" \
        -d "$json_payload" \
        "http://localhost:${port}${API_ENDPOINT}")
    
    # Extract status code and body
    local http_code=$(echo "$response" | tail -n1)
    local body=$(echo "$response" | sed '$d')
    
    print_info "HTTP Status: $http_code"
    
    if [ "$http_code" -eq 200 ]; then
        print_success "Data patch generated successfully!"
        
        # Save to output file
        echo "$body" | jq '.' > "$output_file"
        print_success "Data patch saved to: $output_file"
        
        # Show summary
        print_separator
        print_info "Data patch summary:"
        echo "$body" | jq '.data_patch | to_entries[] | "\(.key): \(.value | length) items"' -r | while read line; do
            print_info "  $line"
        done
        
        return 0
    else
        print_error "Failed to generate data patch"
        print_error "Response: $body"
        return 1
    fi
}

# Cleanup function
cleanup() {
    print_info "Cleaning up..."
    stop_server
}

# Main script logic
main() {
    local port="$DEFAULT_PORT"
    local query_file="$QUERY_FILE"
    local output_file="$OUTPUT_FILE"
    
    # Parse arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                show_help
                exit 0
                ;;
            -p|--port)
                port="$2"
                shift 2
                ;;
            -q|--query-file)
                query_file="$2"
                shift 2
                ;;
            -o|--output)
                output_file="$2"
                shift 2
                ;;
            *)
                print_error "Unknown option: $1"
                show_help
                exit 1
                ;;
        esac
    done
    
    # Validate port
    if ! [[ "$port" =~ ^[0-9]+$ ]]; then
        print_error "Port must be a number, got: $port"
        exit 1
    fi
    
    # Check if jq is installed
    if ! check_command "jq"; then
        print_error "jq is required but not found. Please install it first."
        exit 1
    fi
    
    # Check if curl is installed
    if ! check_command "curl"; then
        print_error "curl is required but not found. Please install it first."
        exit 1
    fi
    
    # Set up trap for cleanup
    trap cleanup EXIT INT TERM
    
    # Start server
    if ! start_server "$port"; then
        exit 1
    fi
    
    # Generate data patch
    if ! generate_data_patch "$port" "$query_file" "$output_file"; then
        exit 1
    fi
    
    print_separator
    print_success "✨ All done!"
}

# Run main function
main "$@"


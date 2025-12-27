#!/bin/bash

# Test Wrapper Script
# Runs server, executes tests, then shuts down server for a given directory
# Usage: ./test-wrapper.sh <directory-name>

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Function to read port from PORT file or use default
get_server_port() {
    local directory=$1
    local default_port=8080
    local port_file="$directory/PORT"
    
    if [ -f "$port_file" ]; then
        local port_value=$(cat "$port_file" | tr -d '[:space:]')
        if [[ "$port_value" =~ ^[0-9]+$ ]] && [ "$port_value" -ge 1 ] && [ "$port_value" -le 65535 ]; then
            echo "$port_value"
            return 0
        else
            print_warning "Invalid port in $port_file: '$port_value'. Using default port $default_port"
        fi
    fi
    echo "$default_port"
}

# Function to cleanup server process
cleanup() {
    if [ ! -z "$SERVER_PID" ]; then
        print_info "Shutting down server (PID: $SERVER_PID)..."
        kill $SERVER_PID 2>/dev/null || true
        wait $SERVER_PID 2>/dev/null || true
        print_success "Server shut down successfully"
    fi
}

# Set up trap to cleanup on exit
trap cleanup EXIT

# Check if directory argument is provided
if [ $# -eq 0 ]; then
    print_error "Usage: $0 <directory-name> [test-case-path-or-ids...]"
    print_info "Examples:"
    print_info "  $0 example-mock-tools-server"
    print_info "  $0 example-mock-tools-server TC-001"
    print_info "  $0 example-mock-tools-server TC-001 TC-003"
    print_info "  $0 external_teleco_agent external_teleco_agent/test_cases/TC-091.json"
    exit 1
fi

DIRECTORY=$1
shift  # Remove the directory argument, leaving test case IDs in $@
TEST_ARGS="$@"  # Capture remaining arguments as test arguments
SERVER_PID=""

# Check if directory exists
if [ ! -d "$DIRECTORY" ]; then
    print_error "Directory '$DIRECTORY' does not exist"
    exit 1
fi

# Check if directory has pyproject.toml
if [ ! -f "$DIRECTORY/pyproject.toml" ]; then
    print_error "Directory '$DIRECTORY' does not contain pyproject.toml"
    exit 1
fi

# Check if tests directory exists
if [ ! -d "$DIRECTORY/tests" ]; then
    print_error "Directory '$DIRECTORY' does not contain tests directory"
    exit 1
fi

# Check if test_integration.py exists
if [ ! -f "$DIRECTORY/tests/test_integration.py" ]; then
    print_error "Directory '$DIRECTORY' does not contain tests/test_integration.py"
    exit 1
fi

print_info "Starting test suite for '$DIRECTORY'"

# Get server port from PORT file or use default
SERVER_PORT=$(get_server_port "$DIRECTORY")
print_info "Using server port: $SERVER_PORT"

# Change to the target directory
cd "$DIRECTORY"

# Check if uv is available
if ! command -v uv &> /dev/null; then
    print_error "uv is not installed or not in PATH"
    exit 1
fi

print_info "Starting server..."

# Start the server in background
uv run main $SERVER_PORT &
SERVER_PID=$!

print_info "Server started with PID: $SERVER_PID"

# Wait for server to be ready (check dynamic port)
print_info "Waiting for server to be ready..."
for i in {1..30}; do
    if curl -s http://localhost:$SERVER_PORT/health &>/dev/null || nc -z localhost $SERVER_PORT 2>/dev/null; then
        print_success "Server is ready!"
        break
    fi
    if [ $i -eq 30 ]; then
        print_error "Server failed to start within 30 seconds"
        exit 1
    fi
    sleep 1
done

# Run the tests
if [ -n "$TEST_ARGS" ]; then
    print_info "Running integration tests with specific test cases: $TEST_ARGS"
    TEST_COMMAND="uv run python tests/test_integration.py $TEST_ARGS"
else
    print_info "Running all integration tests..."
    TEST_COMMAND="uv run python tests/test_integration.py"
fi

if eval $TEST_COMMAND; then
    print_success "All tests passed!"
    TEST_EXIT_CODE=0
else
    print_error "Tests failed!"
    TEST_EXIT_CODE=1
fi

# Cleanup will be handled by the trap
print_info "Test suite completed for '$DIRECTORY'"

exit $TEST_EXIT_CODE 
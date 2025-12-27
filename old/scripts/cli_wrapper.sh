#!/bin/bash

# CLI Wrapper Script
# Starts server, runs CLI MCP client with test case, then shuts down server
# Usage: ./cli_wrapper.sh <test-case-path> [model] [additional-args]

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
    if [ ! -z "$SERVER_PID" ] && [ "$NO_SERVER_START" = false ]; then
        print_info "Shutting down server (PID: $SERVER_PID)..."
        kill $SERVER_PID 2>/dev/null || true
        wait $SERVER_PID 2>/dev/null || true
        print_success "Server shut down successfully"
    fi
}

# Set up trap to cleanup on exit
trap cleanup EXIT

# Parse command line arguments
INTERACTIVE_MODE=false
SAVE_TRANSCRIPT=false
NO_SERVER_START=false
MODEL="anthropic"  # Default model
TEST_CASE_PATH=""
ADDITIONAL_ARGS=()

while [[ $# -gt 0 ]]; do
    case $1 in
        -i|--interactive)
            INTERACTIVE_MODE=true
            shift
            ;;
        -s|--save)
            SAVE_TRANSCRIPT=true
            shift
            ;;
        --no-server-start)
            NO_SERVER_START=true
            shift
            ;;
        --model)
            MODEL="$2"
            shift 2
            ;;
        --*)
            # Additional arguments for CLI client
            ADDITIONAL_ARGS+=("$1")
            if [[ $2 && $2 != --* ]]; then
                ADDITIONAL_ARGS+=("$2")
                shift 2
            else
                shift
            fi
            ;;
        *)
            # Positional argument - should be test case path
            if [[ -z "$TEST_CASE_PATH" ]]; then
                TEST_CASE_PATH="$1"
            else
                print_error "Multiple positional arguments provided. Only test case path is expected."
                exit 1
            fi
            shift
            ;;
    esac
done

# Check if test case argument is provided
if [[ -z "$TEST_CASE_PATH" ]]; then
    print_error "Usage: $0 [OPTIONS] <test-case-path>"
    print_info "Options:"
    print_info "  -i, --interactive    Enable interactive mode"
    print_info "  -s, --save           Save transcript to TC-xxx-transcript.txt"
    print_info "  --no-server-start    Don't start the server (assume it's already running)"
    print_info "  --model MODEL        Specify model (anthropic|openai) [default: anthropic]"
    print_info ""
    print_info "Examples:"
    print_info "  $0 external_teleco_agent/test_cases/TC-001.json"
    print_info "  $0 --model openai external_teleco_agent/test_cases/TC-001.json"
    print_info "  $0 -i --model anthropic external_teleco_agent/test_cases/TC-001.json"
    print_info "  $0 -s external_teleco_agent/test_cases/TC-001.json"
    print_info "  $0 --no-server-start external_teleco_agent/test_cases/TC-001.json"
    print_info "  $0 external_teleco_agent/test_cases/TC-001.json --verbose"
    exit 1
fi

SERVER_PID=""

# Extract directory from test case path
# e.g., external_teleco_agent/test_cases/TC-001.json -> external_teleco_agent
DIRECTORY=$(echo "$TEST_CASE_PATH" | cut -d'/' -f1)

print_info "Extracted directory: $DIRECTORY"

# Check if test case file exists
if [ ! -f "$TEST_CASE_PATH" ]; then
    print_error "Test case file '$TEST_CASE_PATH' does not exist"
    exit 1
fi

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

# Check if CLI directory exists
if [ ! -d "cli" ]; then
    print_error "CLI directory does not exist. Make sure you're running from project root."
    exit 1
fi

print_info "Starting CLI test suite for '$TEST_CASE_PATH' with model '$MODEL'"

# Get server port from PORT file or use default
SERVER_PORT=$(get_server_port "$DIRECTORY")
print_info "Using server port: $SERVER_PORT"

# Setup transcript saving if requested
TRANSCRIPT_FILE=""
if [ "$SAVE_TRANSCRIPT" = true ]; then
    # Extract test case ID from path (e.g., TC-017 from external_teleco_agent/test_cases/TC-017.json)
    TEST_CASE_FILENAME=$(basename "$TEST_CASE_PATH")
    TEST_CASE_ID=$(echo "$TEST_CASE_FILENAME" | sed 's/\.json$//')
    TEST_CASE_DIR=$(dirname "$TEST_CASE_PATH")
    TRANSCRIPT_FILE="$TEST_CASE_DIR/$TEST_CASE_ID-transcript.txt"
    
    print_info "Transcript will be saved to: $TRANSCRIPT_FILE"
    
    # Initialize transcript file with command line
    echo " $(pwd) ($(basename $(pwd)))> scripts/cli_wrapper.sh $*" > "$TRANSCRIPT_FILE"
    
    # Start capturing output to both console and file (append to preserve command line)
    exec > >(tee -a "$TRANSCRIPT_FILE") 2>&1
fi

# Check if uv is available
if ! command -v uv &> /dev/null; then
    print_error "uv is not installed or not in PATH"
    exit 1
fi

# Start server if not disabled
if [ "$NO_SERVER_START" = false ]; then
    print_info "Starting server in '$DIRECTORY'..."

    # Start the server in background
    cd "$DIRECTORY"
    uv run main $SERVER_PORT &
    SERVER_PID=$!
    cd ..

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
else
    print_info "Skipping server start (--no-server-start flag provided)"
    print_info "Assuming server is already running on port $SERVER_PORT"
    
    # Still check if server is available
    print_info "Checking if server is available..."
    if curl -s http://localhost:$SERVER_PORT/health &>/dev/null || nc -z localhost $SERVER_PORT 2>/dev/null; then
        print_success "Server is available on port $SERVER_PORT!"
    else
        print_error "Server is not available on port $SERVER_PORT. Please start the server manually or remove --no-server-start flag."
        exit 1
    fi
fi

# Run the CLI MCP client
print_info "Running CLI MCP client..."
cd cli

# Build CLI command with optional interactive flag
INTERACTIVE_FLAG=""
if [ "$INTERACTIVE_MODE" = true ]; then
    INTERACTIVE_FLAG="--interactive"
fi

# Build the complete command
CLI_COMMAND="uv run cli_mcp_client --model $MODEL --test-case ../$TEST_CASE_PATH --server http://localhost:$SERVER_PORT/mcp/"

# Add interactive flag if enabled
if [[ -n "$INTERACTIVE_FLAG" ]]; then
    CLI_COMMAND="$CLI_COMMAND $INTERACTIVE_FLAG"
fi

# Add additional arguments
if [[ ${#ADDITIONAL_ARGS[@]} -gt 0 ]]; then
    CLI_COMMAND="$CLI_COMMAND ${ADDITIONAL_ARGS[*]}"
fi

print_info "Executing: $CLI_COMMAND"

if eval $CLI_COMMAND; then
    print_success "CLI MCP client completed successfully!"
    CLI_EXIT_CODE=0
else
    print_error "CLI MCP client failed!"
    CLI_EXIT_CODE=1
fi

cd ..

# Cleanup will be handled by the trap
print_info "CLI test suite completed for '$TEST_CASE_PATH'"

if [ "$SAVE_TRANSCRIPT" = true ] && [ -n "$TRANSCRIPT_FILE" ]; then
    print_success "Transcript saved to: $TRANSCRIPT_FILE"
fi

exit $CLI_EXIT_CODE 
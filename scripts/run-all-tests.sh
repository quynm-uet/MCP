#!/bin/bash

# Run All Tests Script
# Runs tests for mcp_core, mcp-tools-library, and external_retail_server_v3
# Usage: 
#   ./run-all-tests.sh              # Run all tests
#   ./run-all-tests.sh -l           # List available test groups
#   ./run-all-tests.sh core         # Run only mcp_core tests
#   ./run-all-tests.sh tools        # Run only mcp-tools-library tests
#   ./run-all-tests.sh server       # Run only external_retail_server_v3 tests
#   ./run-all-tests.sh integration  # Run only integration tests
#   ./run-all-tests.sh core -v      # Run with verbose output
#   ./run-all-tests.sh --skip-typesense  # Skip Typesense tests

set -e  # Exit on any error

# Get script directory for relative paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Source common functions
source "$SCRIPT_DIR/common.sh"

# Function to get test directories for a given group
get_test_dirs() {
    case "$1" in
        core)
            echo "mcp_core"
            ;;
        tools)
            echo "mcp-tools-library"
            ;;
        server)
            echo "mcp_servers/external_retail_server_v3"
            ;;
        integration)
            echo "integration_tests"
            ;;
        all)
            echo "mcp_core mcp-tools-library mcp_servers/external_retail_server_v3 integration_tests"
            ;;
        *)
            return 1
            ;;
    esac
}

# Parse command line arguments
VERBOSE=false
SELECTED_GROUP="all"
SKIP_TYPESENSE=false

while [ $# -gt 0 ]; do
    case $1 in
        -v|--verbose)
            VERBOSE=true
            shift
            ;;
        --skip-typesense)
            SKIP_TYPESENSE=true
            shift
            ;;
        -l|--list)
            echo "Available test groups:"
            echo ""
            echo "  core        - mcp_core"
            echo "  tools       - mcp-tools-library"
            echo "  server      - mcp_servers/external_retail_server_v3"
            echo "  integration - integration_tests"
            echo "  all         - all of the above (default)"
            exit 0
            ;;
        -h|--help)
            echo "Usage: $0 [GROUP] [OPTIONS]"
            echo ""
            echo "Groups:"
            echo "  core        Run mcp_core tests"
            echo "  tools       Run mcp-tools-library tests"
            echo "  server      Run external_retail_server_v3 tests"
            echo "  integration Run integration tests"
            echo "  all         Run all tests (default)"
            echo ""
            echo "Options:"
            echo "  -l, --list           List available test groups"
            echo "  -v, --verbose        Show verbose test output"
            echo "  --skip-typesense     Skip tests that require Typesense"
            echo "  -h, --help           Show this help message"
            exit 0
            ;;
        core|tools|server|integration|all)
            SELECTED_GROUP="$1"
            shift
            ;;
        *)
            print_error "Unknown option: $1"
            echo "Use --help to see available options or -l to list test groups"
            exit 1
            ;;
    esac
done

# Get test directories based on selected group
TEST_DIRS_STR=$(get_test_dirs "$SELECTED_GROUP")
if [ $? -ne 0 ] || [ -z "$TEST_DIRS_STR" ]; then
    print_error "Unknown test group: $SELECTED_GROUP"
    echo "Available groups: core, tools, server, integration, all"
    exit 1
fi

# Convert string to array
read -ra TEST_DIRS <<< "$TEST_DIRS_STR"

# Set pytest options based on verbosity and skip-typesense flag
if [ "$VERBOSE" = true ]; then
    PYTEST_OPTS=(--verbose)
else
    # Quiet mode with short summary
    PYTEST_OPTS=(-q --tb=short)
fi

# Add typesense skip option if requested
if [ "$SKIP_TYPESENSE" = true ]; then
    PYTEST_OPTS+=(-k "not typesense")
    print_info "Skipping Typesense tests..."
fi

# Track results
FAILED_DIRS=()
PASSED_DIRS=()

if [ "$SELECTED_GROUP" = "all" ]; then
    print_info "Starting tests for all components..."
else
    print_info "Starting tests for group: $SELECTED_GROUP"
fi
echo ""

# Run tests for each directory
for dir in "${TEST_DIRS[@]}"; do
    FULL_PATH="$PROJECT_ROOT/$dir"
    
    if [ ! -d "$FULL_PATH" ]; then
        print_error "Directory '$dir' does not exist"
        FAILED_DIRS+=("$dir (not found)")
        continue
    fi
    
    if [ ! -f "$FULL_PATH/pyproject.toml" ]; then
        print_error "Directory '$dir' does not contain pyproject.toml"
        FAILED_DIRS+=("$dir (no pyproject.toml)")
        continue
    fi
    
    print_info "Testing: $dir"
    
    # Change to the target directory
    cd "$FULL_PATH"
    
    # Check if uv is available
    check_command "uv"
    
    # Run pytest
    if uv run pytest "${PYTEST_OPTS[@]}"; then
        print_success "✅ Tests passed for $dir"
        PASSED_DIRS+=("$dir")
    else
        print_error "❌ Tests failed for $dir"
        FAILED_DIRS+=("$dir")
    fi
    
    echo ""
done

# Print summary
print_info "========================================"
print_info "Test Summary"
print_info "========================================"

if [ ${#PASSED_DIRS[@]} -gt 0 ]; then
    print_success "Passed (${#PASSED_DIRS[@]}):"
    for dir in "${PASSED_DIRS[@]}"; do
        echo "  ✅ $dir"
    done
fi

if [ ${#FAILED_DIRS[@]} -gt 0 ]; then
    print_error "Failed (${#FAILED_DIRS[@]}):"
    for dir in "${FAILED_DIRS[@]}"; do
        echo "  ❌ $dir"
    done
    echo ""
    print_error "Some tests failed!"
    exit 1
else
    echo ""
    print_success "All tests passed! 🎉"
fi


#!/bin/bash

# Run Wrapper Script
# Runs server for a given directory
# Usage: ./run-wrapper.sh <directory-name>

set -e  # Exit on any error

# Get script directory for relative paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Source common functions
source "$SCRIPT_DIR/common.sh"

# Check if directory argument is provided
if [ $# -eq 0 ]; then
    print_error "Usage: $0 <directory-name>"
    print_info "Example: $0 example-mock-tools-server"
    exit 1
fi

DIRECTORY=$1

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

print_info "Starting server for '$DIRECTORY'"

# Change to the target directory
cd "$DIRECTORY"

# Check if uv is available
if ! command -v uv &> /dev/null; then
    print_error "uv is not installed or not in PATH"
    exit 1
fi

print_info "Running server..."
print_info "Press Ctrl+C to stop the server"

# Run the server (will run until interrupted)
uv run main 
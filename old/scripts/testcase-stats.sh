#!/bin/bash

# Test Case Evaluation Statistics Script
# Wrapper for the testcase-stats Python module
# Usage: ./testcase-stats.sh <agent-directory> [options]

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

# Function to show usage
show_usage() {
    echo "Test Case Evaluation Statistics Script"
    echo ""
    echo "Usage:"
    echo "  $0 <agent-directory> [options]"
    echo ""
    echo "Arguments:"
    echo "  agent-directory       Agent directory containing test_cases/ subdirectory"
    echo "                       (e.g., external_teleco_agent, external_manufacturing_agent)"
    echo ""
    echo "Options:"
    echo "  -v, --verbose           Enable verbose output during analysis"
    echo "  --output-format FORMAT  Output format: table, json, both (default: both)"
    echo "  --project-root PATH     Path to project root directory"
    echo "  -h, --help             Show this help message"
    echo ""
    echo "Examples:"
    echo "  # Analyze teleco agent test cases"
    echo "  $0 external_teleco_agent"
    echo "  $0 external_teleco_agent --verbose"
    echo ""
    echo "  # Different output formats"
    echo "  $0 external_teleco_agent --output-format table"
    echo "  $0 external_teleco_agent --output-format json"
    echo ""
    echo "This script analyzes test case evaluation JSON files and displays:"
    echo "  • Formatted table of all evaluation results"
    echo "  • Comprehensive statistics including success rates"
    echo "  • Tool call accuracy analysis"
    echo "  • Perfect match rates (all criteria passed)"
}

# Parse command line arguments
AGENT_DIRECTORY=""
CLI_ARGS=()

while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_usage
            exit 0
            ;;
        -v|--verbose)
            CLI_ARGS+=("--verbose")
            shift
            ;;
        --output-format)
            CLI_ARGS+=("--output-format" "$2")
            shift 2
            ;;
        --project-root)
            CLI_ARGS+=("--project-root" "$2")
            shift 2
            ;;
        --*)
            print_error "Unknown option: $1"
            echo ""
            show_usage
            exit 1
            ;;
        *)
            # Positional argument - should be agent directory
            if [[ -z "$AGENT_DIRECTORY" ]]; then
                AGENT_DIRECTORY="$1"
            else
                print_error "Multiple agent directories provided. Only one is allowed."
                exit 1
            fi
            shift
            ;;
    esac
done

# Validate required argument
if [[ -z "$AGENT_DIRECTORY" ]]; then
    print_error "Agent directory is required"
    echo ""
    show_usage
    exit 1
fi

# Check if agent directory exists
if [ ! -d "$AGENT_DIRECTORY" ]; then
    print_error "Agent directory '$AGENT_DIRECTORY' does not exist"
    exit 1
fi

# Check if agent directory has test_cases subdirectory
if [ ! -d "$AGENT_DIRECTORY/test_cases" ]; then
    print_error "Agent directory '$AGENT_DIRECTORY' does not contain test_cases/ subdirectory"
    print_error "Expected structure: $AGENT_DIRECTORY/test_cases/"
    exit 1
fi

# Check if testcase-workflow-cli directory exists
if [ ! -d "testcase-workflow-cli" ]; then
    print_error "testcase-workflow-cli directory does not exist"
    print_error "Make sure you're running from project root"
    exit 1
fi

# Check if uv is available
if ! command -v uv &> /dev/null; then
    print_error "uv is not installed or not in PATH"
    print_error "Install uv: https://docs.astral.sh/uv/"
    exit 1
fi

# Main execution
print_info "Starting Test Case Evaluation Statistics Analysis"
print_info "Agent directory: $AGENT_DIRECTORY"

# Build the command
cli_command="uv run testcase_stats"

# Add the agent directory (absolute path to avoid issues)
absolute_agent_dir=$(realpath "$AGENT_DIRECTORY")
cli_command="$cli_command $absolute_agent_dir"

# Add any additional arguments
if [[ ${#CLI_ARGS[@]} -gt 0 ]]; then
    cli_command="$cli_command ${CLI_ARGS[*]}"
fi

# Change to testcase-workflow-cli directory
pushd testcase-workflow-cli > /dev/null

# Execute the command
if eval $cli_command; then
    popd > /dev/null
    print_success "Test Case Evaluation Statistics completed successfully!"
    exit 0
else
    popd > /dev/null
    print_error "Test Case Evaluation Statistics failed!"
    exit 1
fi 
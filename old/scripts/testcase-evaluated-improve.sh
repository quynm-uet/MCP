#!/bin/bash

# Test Case Evaluated Improvement Script
# Wrapper for the testcase-workflow-cli improving_main Python module
# Usage: ./testcase-evaluated-improve.sh <agent-directory> [options]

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
    echo "Test Case Evaluated Improvement Script"
    echo ""
    echo "Usage:"
    echo "  $0 <agent-directory> [options]"
    echo ""
    echo "Arguments:"
    echo "  agent-directory       Agent directory containing test_cases/ subdirectory"
    echo "                       (e.g., external_teleco_agent, external_manufacturing_agent)"
    echo ""
    echo "Improvement Options (at least one required):"
    echo "  --improve-instruction         Improve agent instructions based on evaluation results"
    echo "  --improve-tools-description   Improve tool descriptions based on evaluation results"
    echo "  --improve-testcase           Improve test cases based on evaluation results"
    echo ""
    echo "Other Options:"
    echo "  --list NUMBERS              Comma-separated list of test case numbers"
    echo "                              (e.g., 1,2,3 for TC-001,TC-002,TC-003)"
    echo "  -v, --verbose               Enable verbose output during analysis and improvement"
    echo "  --dry-run                   Show what would be improved without making changes"
    echo "  --project-root PATH         Override project root directory"
    echo "  --claude-cli-path PATH      Path to Claude CLI executable (default: claude)"
    echo "  --skip-permissions          Skip Claude CLI permissions prompts"
    echo "  -h, --help                  Show this help message"
    echo ""
    echo "Examples:"
    echo "  # Improve agent instructions based on evaluation results"
    echo "  $0 external_teleco_agent --improve-instruction"
    echo ""
    echo "  # Improve tool descriptions with verbose output"
    echo "  $0 external_teleco_agent --improve-tools-description --verbose"
    echo ""
    echo "  # Improve specific test cases"
    echo "  $0 external_teleco_agent --improve-testcase --list 1,2,3"
    echo ""
    echo "  # Dry run to see what would be improved"
    echo "  $0 external_teleco_agent --improve-instruction --dry-run"
    echo ""
    echo "  # Improve all components"
    echo "  $0 external_teleco_agent --improve-instruction --improve-tools-description --improve-testcase"
    echo ""
    echo "This script analyzes evaluation JSON files and evaluation reports for test cases,"
    echo "then uses Claude to improve agent instructions, tool descriptions, or test cases"
    echo "based on the findings."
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
        --improve-instruction)
            CLI_ARGS+=("--improve-instruction")
            shift
            ;;
        --improve-tools-description)
            CLI_ARGS+=("--improve-tools-description")
            shift
            ;;
        --improve-testcase)
            CLI_ARGS+=("--improve-testcase")
            shift
            ;;
        --list)
            CLI_ARGS+=("--list" "$2")
            shift 2
            ;;
        -v|--verbose)
            CLI_ARGS+=("--verbose")
            shift
            ;;
        --dry-run)
            CLI_ARGS+=("--dry-run")
            shift
            ;;
        --project-root)
            CLI_ARGS+=("--project-root" "$2")
            shift 2
            ;;
        --claude-cli-path)
            CLI_ARGS+=("--claude-cli-path" "$2")
            shift 2
            ;;
        --skip-permissions)
            CLI_ARGS+=("--skip-permissions")
            shift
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

# Validate that at least one improvement type is specified
improvement_types=()
for arg in "${CLI_ARGS[@]}"; do
    case $arg in
        --improve-instruction|--improve-tools-description|--improve-testcase)
            improvement_types+=("$arg")
            ;;
    esac
done

if [[ ${#improvement_types[@]} -eq 0 ]]; then
    print_error "At least one improvement type must be specified"
    echo ""
    echo "Use one or more of:"
    echo "  • --improve-instruction"
    echo "  • --improve-tools-description"
    echo "  • --improve-testcase"
    echo ""
    show_usage
    exit 1
fi

# Main execution
print_info "Starting Test Case Evaluated Improvement Analysis"
print_info "Agent directory: $AGENT_DIRECTORY"
print_info "Improvement types: ${improvement_types[*]}"

# Build the command
cli_command="uv run testcase_improve"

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
    print_success "Test Case Evaluated Improvement completed successfully!"
    exit 0
else
    popd > /dev/null
    print_error "Test Case Evaluated Improvement failed!"
    exit 1
fi

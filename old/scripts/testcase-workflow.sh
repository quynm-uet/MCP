#!/bin/bash

# Test Case Improvement Workflow Script
# Wrapper for the testcase-workflow-cli Python module
# Usage: ./testcase-workflow.sh <test-case-path> [options]
#    or: ./testcase-workflow.sh <agent-directory> -f <from> -t <to> [options]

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
    echo "Test Case Improvement Workflow Script"
    echo ""
    echo "Usage:"
    echo "  $0 <test-case-path> [options]                    # Single test case"
    echo "  $0 <agent-directory> -f <from> -t <to> [options] # Range of test cases"
    echo ""
    echo "Arguments:"
    echo "  test-case-path    Path to test case JSON file (e.g., external_teleco_agent/test_cases/TC-053.json)"
    echo "  agent-directory   Agent directory (e.g., external_teleco_agent)"
    echo ""
    echo "Range Options:"
    echo "  -f, --from NUMBER      Start test case number (e.g., 69 for TC-069.json)"
    echo "  -t, --to NUMBER        End test case number (e.g., 88 for TC-088.json)"
    echo ""
    echo "Other Options:"
    echo "  -v, --verbose           Enable verbose output"
    echo "  --dry-run              Show what would be executed without running"
    echo "  --claude-path PATH     Path to Claude CLI executable"
    echo "  --no-skip-permissions  Don't add --dangerously-skip-permissions to Claude"
    echo "  --implement-tools      Automatically implement missing tools before workflow"
    echo "  -h, --help             Show this help message"
    echo ""
    echo "Examples:"
    echo "  # Single test case"
    echo "  $0 external_teleco_agent/test_cases/TC-053.json"
    echo "  $0 external_teleco_agent/test_cases/TC-053.json --verbose"
    echo ""
    echo "  # Range of test cases"
    echo "  $0 external_teleco_agent -f 69 -t 88"
    echo "  $0 external_teleco_agent -f 69 -t 88 --verbose --dry-run"
    echo "  $0 external_teleco_agent -f 69 -t 88 --implement-tools"
    echo ""
    echo "This script automates the workflow:"
    echo "  0. Check and implement missing tools (if --implement-tools is used)"
    echo "  1. Improve test case using Claude and testcase improvement workflow"
    echo "  2. Execute test case using CLI wrapper to generate transcript"
    echo "  3. Evaluate transcript using Claude and transcript evaluation workflow"
}

# Parse command line arguments
TESTCASE_PATH=""
AGENT_DIRECTORY=""
FROM_NUMBER=""
TO_NUMBER=""
CLI_ARGS=()
POSITIONAL_ARG=""

while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_usage
            exit 0
            ;;
        -f|--from)
            FROM_NUMBER="$2"
            shift 2
            ;;
        -t|--to)
            TO_NUMBER="$2"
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
        --claude-path)
            CLI_ARGS+=("--claude-path" "$2")
            shift 2
            ;;
        --no-skip-permissions)
            CLI_ARGS+=("--no-skip-permissions")
            shift
            ;;
        --implement-tools)
            CLI_ARGS+=("--implement-tools")
            shift
            ;;
        --*)
            print_error "Unknown option: $1"
            echo ""
            show_usage
            exit 1
            ;;
        *)
            # Positional argument - store it, we'll determine its purpose later
            if [[ -z "$POSITIONAL_ARG" ]]; then
                POSITIONAL_ARG="$1"
            else
                print_error "Multiple positional arguments provided."
                exit 1
            fi
            shift
            ;;
    esac
done

# Determine if we're in range mode or single test case mode
if [[ -n "$FROM_NUMBER" || -n "$TO_NUMBER" ]]; then
    # Range mode
    AGENT_DIRECTORY="$POSITIONAL_ARG"
else
    # Single test case mode
    TESTCASE_PATH="$POSITIONAL_ARG"
fi

# Validate arguments based on mode
if [[ -n "$FROM_NUMBER" || -n "$TO_NUMBER" ]]; then
    # Range mode validation
    if [[ -z "$AGENT_DIRECTORY" ]]; then
        print_error "Agent directory is required when using range mode (-f/-t)"
        echo ""
        show_usage
        exit 1
    fi
    
    if [[ -z "$FROM_NUMBER" || -z "$TO_NUMBER" ]]; then
        print_error "Both -f/--from and -t/--to are required for range mode"
        echo ""
        show_usage
        exit 1
    fi
    
    # Validate numbers
    if ! [[ "$FROM_NUMBER" =~ ^[0-9]+$ ]] || ! [[ "$TO_NUMBER" =~ ^[0-9]+$ ]]; then
        print_error "From and to numbers must be positive integers"
        exit 1
    fi
    
    if [[ "$FROM_NUMBER" -gt "$TO_NUMBER" ]]; then
        print_error "From number ($FROM_NUMBER) cannot be greater than to number ($TO_NUMBER)"
        exit 1
    fi
    
    # Check if agent directory exists
    if [ ! -d "$AGENT_DIRECTORY" ]; then
        print_error "Agent directory '$AGENT_DIRECTORY' does not exist"
        exit 1
    fi
    
    # Check if test_cases directory exists
    if [ ! -d "$AGENT_DIRECTORY/test_cases" ]; then
        print_error "Test cases directory '$AGENT_DIRECTORY/test_cases' does not exist"
        exit 1
    fi
    
else
    # Single test case mode validation
    if [[ -z "$TESTCASE_PATH" ]]; then
        print_error "Test case path is required"
        echo ""
        show_usage
        exit 1
    fi
    
    # Check if test case file exists
    if [ ! -f "$TESTCASE_PATH" ]; then
        print_error "Test case file '$TESTCASE_PATH' does not exist"
        exit 1
    fi
    
    # Validate test case file name pattern
    TESTCASE_FILENAME=$(basename "$TESTCASE_PATH")
    if [[ ! "$TESTCASE_FILENAME" =~ ^TC-.*\.json$ ]]; then
        print_error "Test case file must follow pattern 'TC-*.json'"
        print_error "Given: $TESTCASE_FILENAME"
        exit 1
    fi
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

# Function to format test case number with leading zeros
format_tc_number() {
    local number=$1
    printf "%03d" "$number"
}

# Function to run workflow on a single test case
run_single_workflow() {
    local testcase_path=$1
    local testcase_name=$(basename "$testcase_path")
    
    print_info "Processing: $testcase_name"
    
    # Build the command
    local cli_command="uv run testcase_workflow --improve-testcase"
    
    # Add the test case path (absolute path to avoid issues)
    local absolute_testcase_path=$(realpath "$testcase_path")
    cli_command="$cli_command $absolute_testcase_path"
    
    # Add any additional arguments
    if [[ ${#CLI_ARGS[@]} -gt 0 ]]; then
        cli_command="$cli_command ${CLI_ARGS[*]}"
    fi
    
    # Change to testcase-workflow-cli directory
    pushd testcase-workflow-cli > /dev/null
    
    # Execute the command
    if eval $cli_command; then
        print_success "✅ $testcase_name completed successfully"
        popd > /dev/null
        return 0
    else
        print_error "❌ $testcase_name failed"
        popd > /dev/null
        return 1
    fi
}

# Main execution logic
if [[ -n "$FROM_NUMBER" || -n "$TO_NUMBER" ]]; then
    # Range mode - process multiple test cases
    print_info "Starting Test Case Improvement Workflow for range: TC-$(format_tc_number $FROM_NUMBER) to TC-$(format_tc_number $TO_NUMBER)"
    print_info "Agent directory: $AGENT_DIRECTORY"
    
    # Initialize counters
    total_count=0
    success_count=0
    failed_count=0
    skipped_count=0
    
    # Arrays to track results
    successful_cases=()
    failed_cases=()
    skipped_cases=()
    
    # Process each test case in the range
    for ((i=FROM_NUMBER; i<=TO_NUMBER; i++)); do
        tc_number=$(format_tc_number $i)
        testcase_file="TC-${tc_number}.json"
        testcase_path="$AGENT_DIRECTORY/test_cases/$testcase_file"
        
        total_count=$((total_count + 1))
        
        # Check if test case file exists
        if [ ! -f "$testcase_path" ]; then
            print_warning "Skipping $testcase_file (file does not exist)"
            skipped_count=$((skipped_count + 1))
            skipped_cases+=("$testcase_file")
            continue
        fi
        
        # Run workflow on this test case
        if run_single_workflow "$testcase_path"; then
            success_count=$((success_count + 1))
            successful_cases+=("$testcase_file")
        else
            failed_count=$((failed_count + 1))
            failed_cases+=("$testcase_file")
        fi
        
        # Add some spacing between test cases
        echo ""
    done
    
    # Print summary
    echo "================================="
    print_info "WORKFLOW SUMMARY"
    echo "================================="
    print_info "Total processed: $total_count"
    print_success "Successful: $success_count"
    print_error "Failed: $failed_count"
    print_warning "Skipped: $skipped_count"
    
    if [[ ${#successful_cases[@]} -gt 0 ]]; then
        echo ""
        print_success "Successful test cases:"
        for case in "${successful_cases[@]}"; do
            echo "  ✅ $case"
        done
    fi
    
    if [[ ${#failed_cases[@]} -gt 0 ]]; then
        echo ""
        print_error "Failed test cases:"
        for case in "${failed_cases[@]}"; do
            echo "  ❌ $case"
        done
    fi
    
    if [[ ${#skipped_cases[@]} -gt 0 ]]; then
        echo ""
        print_warning "Skipped test cases:"
        for case in "${skipped_cases[@]}"; do
            echo "  ⏭️  $case"
        done
    fi
    
    # Exit with appropriate code
    if [[ $failed_count -eq 0 ]]; then
        print_success "All workflows completed successfully!"
        exit 0
    else
        print_error "Some workflows failed!"
        exit 1
    fi
    
else
    # Single test case mode - original behavior
    print_info "Starting Test Case Improvement Workflow for: $TESTCASE_PATH"
    
    if run_single_workflow "$TESTCASE_PATH"; then
        print_success "Test Case Improvement Workflow completed successfully!"
        exit 0
    else
        print_error "Test Case Improvement Workflow failed!"
        exit 1
    fi
fi 
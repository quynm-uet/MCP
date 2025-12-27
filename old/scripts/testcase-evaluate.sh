#!/bin/bash

# Test Case Evaluation Script
# Wrapper for the testcase-workflow-cli Python module
# Usage: ./testcase-evaluate.sh <test-case-path> [options]
#    or: ./testcase-evaluate.sh <agent-directory> -f <from> -t <to> [options]
#    or: ./testcase-evaluate.sh <agent-directory> --list <numbers> [options]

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

# Function to start server in background
start_server() {
    local agent_dir=$1
    print_info "Starting server in $agent_dir..."
    
    # Change to agent directory and start server
    pushd "$agent_dir" > /dev/null
    uv run main &
    SERVER_PID=$!
    popd > /dev/null
    
    # Wait for server to be ready (check port 8080)
    print_info "Waiting for server to be ready..."
    local max_attempts=30
    local attempt=0
    
    while [ $attempt -lt $max_attempts ]; do
        if curl -s http://localhost:8080/health > /dev/null 2>&1; then
            print_success "Server is ready!"
            return 0
        fi
        sleep 1
        attempt=$((attempt + 1))
    done
    
    print_error "Server failed to start within 30 seconds"
    return 1
}

# Function to stop server
stop_server() {
    if [ -n "$SERVER_PID" ]; then
        print_info "Stopping server (PID: $SERVER_PID)..."
        kill $SERVER_PID 2>/dev/null
        wait $SERVER_PID 2>/dev/null
        SERVER_PID=""
    fi
}

# Cleanup function
cleanup() {
    stop_server
    # Kill any remaining background jobs
    jobs -p | xargs -r kill 2>/dev/null
}

# Set trap for cleanup on script exit
trap cleanup EXIT

# Function to show usage
show_usage() {
    echo "Test Case Evaluation Script"
    echo ""
    echo "Usage:"
    echo "  $0 <test-case-path> [options]                         # Single test case"
    echo "  $0 <agent-directory> -f <from> -t <to> [options]      # Range of test cases"
    echo "  $0 <agent-directory> --list <numbers> [options]       # Specific test cases"
    echo ""
    echo "Arguments:"
    echo "  test-case-path    Path to test case JSON file (e.g., external_teleco_agent/test_cases/TC-053.json)"
    echo "  agent-directory   Agent directory (e.g., external_teleco_agent)"
    echo ""
    echo "Range Options:"
    echo "  -f, --from NUMBER      Start test case number (e.g., 69 for TC-069.json)"
    echo "  -t, --to NUMBER        End test case number (e.g., 88 for TC-088.json)"
    echo ""
    echo "List Options:"
    echo "  -l, --list NUMBERS     Comma-separated list or space-separated numbers"
    echo "                         (e.g., --list 1,5,10,15 or --list 1 5 10 15)"
    echo ""
    echo "Other Options:"
    echo "  -v, --verbose           Enable verbose output"
    echo "  --dry-run              Show what would be executed without running"
    echo "  --claude-path PATH     Path to Claude CLI executable"
    echo "  --no-skip-permissions  Don't add --dangerously-skip-permissions to Claude"
    echo "  --implement-tools      Automatically implement missing tools before evaluation"
    echo "  --no-run-feasibility   Run feasibility check instead of full evaluation"
    echo "  --parallel             Start server and run evaluations in parallel (parallelism of 5)"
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
    echo ""
    echo "  # Specific test cases (comma-separated)"
    echo "  $0 external_teleco_agent --list 1,5,10,15"
    echo "  $0 external_teleco_agent --list 1,5,10,15 --verbose"
    echo ""
    echo "  # Specific test cases (space-separated)"
    echo "  $0 external_teleco_agent --list 1 5 10 15"
    echo "  $0 external_teleco_agent --list 1 5 10 15 --implement-tools"
    echo ""
    echo "  # Feasibility check"
    echo "  $0 external_teleco_agent/test_cases/TC-053.json --no-run-feasibility"
    echo "  $0 external_teleco_agent -f 1 -t 5 --no-run-feasibility"
    echo ""
    echo "  # Parallel execution"
    echo "  $0 external_teleco_agent -f 1 -t 10 --parallel"
    echo "  $0 external_teleco_agent --list 1,5,10,15 --parallel --verbose"
    echo ""
    echo "This script automates the workflow:"
    echo "  0. Check and implement missing tools (if --implement-tools is used)"
    echo "  1. Execute test case using CLI wrapper to generate transcript"
    echo "  2. Evaluate transcript using Claude and transcript evaluation workflow"
    echo "     (or run feasibility check if --no-run-feasibility is used)"
    echo ""
    echo "With --parallel flag:"
    echo "  0. Start server in agent directory using 'uv run main'"
    echo "  1. Run evaluations in parallel with parallelism of 5"
    echo "  2. Pass --no-server-start to testcase_workflow commands"
}

# Parse command line arguments
TESTCASE_PATH=""
AGENT_DIRECTORY=""
FROM_NUMBER=""
TO_NUMBER=""
LIST_NUMBERS=()
CLI_ARGS=()
POSITIONAL_ARG=""
PARSING_LIST=false
PARALLEL_MODE=false
RUN_FEASIBILITY=false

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
        -l|--list)
            PARSING_LIST=true
            shift
            # Continue to parse list items
            ;;
        --parallel)
            PARSING_LIST=false
            PARALLEL_MODE=true
            shift
            ;;
        -v|--verbose)
            if [[ "$PARSING_LIST" == true ]]; then
                # This is actually a list item, not a flag
                if [[ "$1" =~ ^[0-9,]+$ ]]; then
                    # Contains numbers and commas, treat as list item
                    LIST_NUMBERS+=("$1")
                    shift
                    continue
                else
                    # This is the verbose flag
                    PARSING_LIST=false
                    CLI_ARGS+=("--verbose")
                    shift
                fi
            else
                CLI_ARGS+=("--verbose")
                shift
            fi
            ;;
        --dry-run)
            PARSING_LIST=false
            CLI_ARGS+=("--dry-run")
            shift
            ;;
        --claude-path)
            PARSING_LIST=false
            CLI_ARGS+=("--claude-path" "$2")
            shift 2
            ;;
        --no-skip-permissions)
            PARSING_LIST=false
            CLI_ARGS+=("--no-skip-permissions")
            shift
            ;;
        --implement-tools)
            PARSING_LIST=false
            CLI_ARGS+=("--implement-tools")
            shift
            ;;
        --no-run-feasibility)
            PARSING_LIST=false
            RUN_FEASIBILITY=true
            shift
            ;;
        --*)
            PARSING_LIST=false
            print_error "Unknown option: $1"
            echo ""
            show_usage
            exit 1
            ;;
        *)
            if [[ "$PARSING_LIST" == true ]]; then
                # This is a list item
                if [[ "$1" =~ ^[0-9,]+$ ]]; then
                    LIST_NUMBERS+=("$1")
                else
                    # Not a number, stop parsing list
                    PARSING_LIST=false
                    # Treat as positional argument
                    if [[ -z "$POSITIONAL_ARG" ]]; then
                        POSITIONAL_ARG="$1"
                    else
                        print_error "Multiple positional arguments provided."
                        exit 1
                    fi
                fi
            else
                # Positional argument - store it, we'll determine its purpose later
                if [[ -z "$POSITIONAL_ARG" ]]; then
                    POSITIONAL_ARG="$1"
                else
                    print_error "Multiple positional arguments provided."
                    exit 1
                fi
            fi
            shift
            ;;
    esac
done

# Process list numbers - handle both comma-separated and space-separated
FINAL_LIST_NUMBERS=()
for item in "${LIST_NUMBERS[@]}"; do
    if [[ "$item" == *","* ]]; then
        # Comma-separated, split it
        IFS=',' read -ra SPLIT_NUMBERS <<< "$item"
        for num in "${SPLIT_NUMBERS[@]}"; do
            # Trim whitespace and validate
            num=$(echo "$num" | xargs)
            if [[ "$num" =~ ^[0-9]+$ ]]; then
                FINAL_LIST_NUMBERS+=("$num")
            else
                print_error "Invalid number in list: '$num'"
                exit 1
            fi
        done
    else
        # Single number
        if [[ "$item" =~ ^[0-9]+$ ]]; then
            FINAL_LIST_NUMBERS+=("$item")
        else
            print_error "Invalid number in list: '$item'"
            exit 1
        fi
    fi
done

# Determine mode based on what parameters were provided
MODE=""
if [[ ${#FINAL_LIST_NUMBERS[@]} -gt 0 ]]; then
    MODE="list"
    AGENT_DIRECTORY="$POSITIONAL_ARG"
elif [[ -n "$FROM_NUMBER" || -n "$TO_NUMBER" ]]; then
    MODE="range"
    AGENT_DIRECTORY="$POSITIONAL_ARG"
else
    MODE="single"
    TESTCASE_PATH="$POSITIONAL_ARG"
fi

# Validate arguments based on mode
if [[ "$MODE" == "list" ]]; then
    # List mode validation
    if [[ -z "$AGENT_DIRECTORY" ]]; then
        print_error "Agent directory is required when using list mode (--list)"
        echo ""
        show_usage
        exit 1
    fi
    
    if [[ ${#FINAL_LIST_NUMBERS[@]} -eq 0 ]]; then
        print_error "At least one test case number is required for list mode"
        echo ""
        show_usage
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
    
elif [[ "$MODE" == "range" ]]; then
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

# Validate parallel mode usage
if [[ "$PARALLEL_MODE" == true && "$MODE" == "single" ]]; then
    print_warning "Parallel mode is not applicable for single test case evaluation"
    PARALLEL_MODE=false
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

# Check if curl is available (needed for parallel mode server health check)
if [[ "$PARALLEL_MODE" == true ]] && ! command -v curl &> /dev/null; then
    print_error "curl is not installed or not in PATH"
    print_error "curl is required for parallel mode to check server health"
    exit 1
fi

# Function to format test case number with leading zeros
format_tc_number() {
    local number=$1
    printf "%03d" "$number"
}

# Function to run evaluation on a single test case
run_single_evaluation() {
    local testcase_path=$1
    local testcase_name=$(basename "$testcase_path")
    
    if [[ "$RUN_FEASIBILITY" == true ]]; then
        print_info "Running feasibility check for: $testcase_name"
    else
        print_info "Processing: $testcase_name"
    fi
    
    # Build the command with appropriate tool and transcript evaluation rule
    if [[ "$RUN_FEASIBILITY" == true ]]; then
        local cli_command="uv run testcase_feasibility --transcript-eval-rule .cursor/rules/feasibility-check.mdc"
    else
        local cli_command="uv run testcase_workflow --transcript-eval-rule .cursor/rules/transcript_eval_detailed.mdc"
    fi
    
    # Add --no-server-start if in parallel mode
    if [[ "$PARALLEL_MODE" == true ]] && [[ "$RUN_FEASIBILITY" == false ]]; then
        cli_command="$cli_command --no-server-start"
    fi
    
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
        if [[ "$RUN_FEASIBILITY" == true ]]; then
            print_success "✅ $testcase_name feasibility check completed successfully"
        else
            print_success "✅ $testcase_name completed successfully"
        fi
        popd > /dev/null
        return 0
    else
        if [[ "$RUN_FEASIBILITY" == true ]]; then
            print_error "❌ $testcase_name feasibility check failed"
        else
            print_error "❌ $testcase_name failed"
        fi
        popd > /dev/null
        return 1
    fi
}

# Function to run evaluation in parallel (background job)
run_parallel_evaluation() {
    local testcase_path=$1
    local result_file=$2
    
    if run_single_evaluation "$testcase_path"; then
        echo "SUCCESS:$(basename "$testcase_path")" > "$result_file"
    else
        echo "FAILED:$(basename "$testcase_path")" > "$result_file"
    fi
}

# Function to run multiple evaluations in parallel with limited concurrency
run_parallel_evaluations() {
    local testcases=("$@")
    local max_parallel=5
    local active_jobs=0
    local job_pids=()
    local result_files=()
    
    # Create temporary directory for results
    local temp_dir=$(mktemp -d)
    
    print_info "Running ${#testcases[@]} evaluations with parallelism of $max_parallel"
    
    for testcase_path in "${testcases[@]}"; do
        # Wait if we've reached max parallel jobs
        while [[ $active_jobs -ge $max_parallel ]]; do
            # Check for completed jobs
            for i in "${!job_pids[@]}"; do
                local pid=${job_pids[$i]}
                if ! kill -0 "$pid" 2>/dev/null; then
                    # Job completed, remove from active list
                    wait "$pid"
                    unset job_pids[$i]
                    active_jobs=$((active_jobs - 1))
                fi
            done
            
            # Repack array to remove gaps
            job_pids=($(printf '%s\n' "${job_pids[@]}" | grep -v '^$'))
            
            # Small delay to avoid busy waiting
            sleep 0.1
        done
        
        # Start new job
        local result_file="$temp_dir/result_$(basename "$testcase_path")"
        result_files+=("$result_file")
        
        run_parallel_evaluation "$testcase_path" "$result_file" &
        local new_pid=$!
        job_pids+=("$new_pid")
        active_jobs=$((active_jobs + 1))
        
        print_info "Started evaluation for $(basename "$testcase_path") (PID: $new_pid)"
    done
    
    # Wait for all remaining jobs to complete
    print_info "Waiting for all evaluations to complete..."
    for pid in "${job_pids[@]}"; do
        if [[ -n "$pid" ]]; then
            wait "$pid"
        fi
    done
    
    # Collect results
    local successful_cases=()
    local failed_cases=()
    
    for result_file in "${result_files[@]}"; do
        if [[ -f "$result_file" ]]; then
            local result=$(cat "$result_file")
            local status=${result%%:*}
            local testcase=${result##*:}
            
            if [[ "$status" == "SUCCESS" ]]; then
                successful_cases+=("$testcase")
            else
                failed_cases+=("$testcase")
            fi
        fi
    done
    
    # Cleanup temp directory
    rm -rf "$temp_dir"
    
    # Return results via global arrays
    PARALLEL_SUCCESSFUL_CASES=("${successful_cases[@]}")
    PARALLEL_FAILED_CASES=("${failed_cases[@]}")
}

# Main execution logic
if [[ "$MODE" == "list" ]]; then
    # List mode - process specific test cases
    if [[ "$RUN_FEASIBILITY" == true ]]; then
        print_info "Starting Feasibility Check for: $AGENT_DIRECTORY"
    else
        print_info "Starting Test Case Evaluation for: $AGENT_DIRECTORY"
    fi
    print_info "Test cases: ${FINAL_LIST_NUMBERS[@]}"
    
    # Start server if in parallel mode and not running feasibility check
    if [[ "$PARALLEL_MODE" == true && "$RUN_FEASIBILITY" == false ]]; then
        if ! start_server "$AGENT_DIRECTORY"; then
            print_error "Failed to start server. Exiting."
            exit 1
        fi
    fi
    
    # Initialize counters
    total_count=0
    success_count=0
    failed_count=0
    skipped_count=0
    
    # Arrays to track results
    successful_cases=()
    failed_cases=()
    skipped_cases=()
    
    # Collect valid test case paths
    valid_testcases=()
    
    # Process each test case in the list
    for num in "${FINAL_LIST_NUMBERS[@]}"; do
        tc_number=$(format_tc_number $num)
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
        
        valid_testcases+=("$testcase_path")
    done
    
    # Run evaluations
    if [[ "$PARALLEL_MODE" == true && ${#valid_testcases[@]} -gt 0 ]]; then
        # Run in parallel
        run_parallel_evaluations "${valid_testcases[@]}"
        
        # Get results from parallel execution
        successful_cases=("${PARALLEL_SUCCESSFUL_CASES[@]}")
        failed_cases=("${PARALLEL_FAILED_CASES[@]}")
        success_count=${#successful_cases[@]}
        failed_count=${#failed_cases[@]}
    else
        # Run sequentially (original behavior)
        for testcase_path in "${valid_testcases[@]}"; do
            testcase_file=$(basename "$testcase_path")
            
            # Run evaluation on this test case
            if run_single_evaluation "$testcase_path"; then
                success_count=$((success_count + 1))
                successful_cases+=("$testcase_file")
            else
                failed_count=$((failed_count + 1))
                failed_cases+=("$testcase_file")
            fi
            
            # Add some spacing between test cases
            echo ""
        done
    fi
    
    # Print summary
    echo "================================="
    if [[ "$RUN_FEASIBILITY" == true ]]; then
        print_info "FEASIBILITY CHECK SUMMARY"
    else
        print_info "EVALUATION SUMMARY"
    fi
    echo "================================="
    print_info "Total processed: $total_count"
    print_success "Successful: $success_count"
    print_error "Failed: $failed_count"
    print_warning "Skipped: $skipped_count"
    
    if [[ ${#successful_cases[@]} -gt 0 ]]; then
        echo ""
        if [[ "$RUN_FEASIBILITY" == true ]]; then
            print_success "Successful feasibility checks:"
        else
            print_success "Successful test cases:"
        fi
        for case in "${successful_cases[@]}"; do
            echo "  ✅ $case"
        done
    fi
    
    if [[ ${#failed_cases[@]} -gt 0 ]]; then
        echo ""
        if [[ "$RUN_FEASIBILITY" == true ]]; then
            print_error "Failed feasibility checks:"
        else
            print_error "Failed test cases:"
        fi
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
        if [[ "$RUN_FEASIBILITY" == true ]]; then
            print_success "All feasibility checks completed successfully!"
        else
            print_success "All evaluations completed successfully!"
        fi
        exit 0
    else
        if [[ "$RUN_FEASIBILITY" == true ]]; then
            print_error "Some feasibility checks failed!"
        else
            print_error "Some evaluations failed!"
        fi
        exit 1
    fi
    
elif [[ "$MODE" == "range" ]]; then
    # Range mode - process multiple test cases
    if [[ "$RUN_FEASIBILITY" == true ]]; then
        print_info "Starting Feasibility Check for range: TC-$(format_tc_number $FROM_NUMBER) to TC-$(format_tc_number $TO_NUMBER)"
    else
        print_info "Starting Test Case Evaluation for range: TC-$(format_tc_number $FROM_NUMBER) to TC-$(format_tc_number $TO_NUMBER)"
    fi
    print_info "Agent directory: $AGENT_DIRECTORY"
    
    # Start server if in parallel mode and not running feasibility check
    if [[ "$PARALLEL_MODE" == true && "$RUN_FEASIBILITY" == false ]]; then
        if ! start_server "$AGENT_DIRECTORY"; then
            print_error "Failed to start server. Exiting."
            exit 1
        fi
    fi
    
    # Initialize counters
    total_count=0
    success_count=0
    failed_count=0
    skipped_count=0
    
    # Arrays to track results
    successful_cases=()
    failed_cases=()
    skipped_cases=()
    
    # Collect valid test case paths
    valid_testcases=()
    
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
        
        valid_testcases+=("$testcase_path")
    done
    
    # Run evaluations
    if [[ "$PARALLEL_MODE" == true && ${#valid_testcases[@]} -gt 0 ]]; then
        # Run in parallel
        run_parallel_evaluations "${valid_testcases[@]}"
        
        # Get results from parallel execution
        successful_cases=("${PARALLEL_SUCCESSFUL_CASES[@]}")
        failed_cases=("${PARALLEL_FAILED_CASES[@]}")
        success_count=${#successful_cases[@]}
        failed_count=${#failed_cases[@]}
    else
        # Run sequentially (original behavior)
        for testcase_path in "${valid_testcases[@]}"; do
            testcase_file=$(basename "$testcase_path")
            
            # Run evaluation on this test case
            if run_single_evaluation "$testcase_path"; then
                success_count=$((success_count + 1))
                successful_cases+=("$testcase_file")
            else
                failed_count=$((failed_count + 1))
                failed_cases+=("$testcase_file")
            fi
            
            # Add some spacing between test cases
            echo ""
        done
    fi
    
    # Print summary
    echo "================================="
    if [[ "$RUN_FEASIBILITY" == true ]]; then
        print_info "FEASIBILITY CHECK SUMMARY"
    else
        print_info "EVALUATION SUMMARY"
    fi
    echo "================================="
    print_info "Total processed: $total_count"
    print_success "Successful: $success_count"
    print_error "Failed: $failed_count"
    print_warning "Skipped: $skipped_count"
    
    if [[ ${#successful_cases[@]} -gt 0 ]]; then
        echo ""
        if [[ "$RUN_FEASIBILITY" == true ]]; then
            print_success "Successful feasibility checks:"
        else
            print_success "Successful test cases:"
        fi
        for case in "${successful_cases[@]}"; do
            echo "  ✅ $case"
        done
    fi
    
    if [[ ${#failed_cases[@]} -gt 0 ]]; then
        echo ""
        if [[ "$RUN_FEASIBILITY" == true ]]; then
            print_error "Failed feasibility checks:"
        else
            print_error "Failed test cases:"
        fi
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
        if [[ "$RUN_FEASIBILITY" == true ]]; then
            print_success "All feasibility checks completed successfully!"
        else
            print_success "All evaluations completed successfully!"
        fi
        exit 0
    else
        if [[ "$RUN_FEASIBILITY" == true ]]; then
            print_error "Some feasibility checks failed!"
        else
            print_error "Some evaluations failed!"
        fi
        exit 1
    fi
    
else
    # Single test case mode - original behavior
    if [[ "$PARALLEL_MODE" == true ]]; then
        print_warning "Parallel mode is not supported for single test case evaluation"
        print_info "Running in sequential mode instead"
    fi
    
    if [[ "$RUN_FEASIBILITY" == true ]]; then
        print_info "Starting Feasibility Check for: $TESTCASE_PATH"
    else
        print_info "Starting Test Case Evaluation for: $TESTCASE_PATH"
    fi
    
    if run_single_evaluation "$TESTCASE_PATH"; then
        if [[ "$RUN_FEASIBILITY" == true ]]; then
            print_success "Feasibility Check completed successfully!"
        else
            print_success "Test Case Evaluation completed successfully!"
        fi
        exit 0
    else
        if [[ "$RUN_FEASIBILITY" == true ]]; then
            print_error "Feasibility Check failed!"
        else
            print_error "Test Case Evaluation failed!"
        fi
        exit 1
    fi
fi

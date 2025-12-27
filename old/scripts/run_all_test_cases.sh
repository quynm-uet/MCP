#!/bin/bash

# Script to run all test cases and save outputs to separate files
# Usage: ./scripts/run_all_test_cases.sh <server-directory>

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

# Parse command line arguments
if [ $# -eq 0 ]; then
    print_error "Usage: $0 <server-directory>"
    print_info "Example: $0 internal_healthcare_agent"
    exit 1
fi

DIRECTORY="$1"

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

# Configuration
TEST_CASES_DIR="${DIRECTORY}/test_cases"
OUTPUT_DIR="test_case_outputs"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
RUN_OUTPUT_DIR="${OUTPUT_DIR}/run_${TIMESTAMP}"
MAX_CONCURRENT_JOBS=5
SERVER_PID=""

print_info "=== Test Case Runner (Parallel) ==="
print_info "Starting test case execution at $(date)"
print_info "Server directory: ${DIRECTORY}"
print_info "Test cases directory: ${TEST_CASES_DIR}"
print_info "Output directory: ${RUN_OUTPUT_DIR}"
print_info "Max concurrent jobs: ${MAX_CONCURRENT_JOBS}"
echo

# Check if uv is available
if ! command -v uv &> /dev/null; then
    print_error "uv command not found. Please install uv first."
    exit 1
fi

# Check if test cases directory exists
if [ ! -d "$TEST_CASES_DIR" ]; then
    print_error "Test cases directory not found at $TEST_CASES_DIR"
    exit 1
fi

# Create output directory
mkdir -p "$RUN_OUTPUT_DIR"
print_success "Created output directory: $RUN_OUTPUT_DIR"

# Find all test case files
TEST_CASES=($(find "$TEST_CASES_DIR" -name "TC-*.json" -type f | sort))

if [ ${#TEST_CASES[@]} -eq 0 ]; then
    print_error "No test case files found in $TEST_CASES_DIR"
    exit 1
fi

print_info "Found ${#TEST_CASES[@]} test case files"
echo

# Start the server
print_info "Starting server in '$DIRECTORY'..."
cd "$DIRECTORY"
uv run main &
SERVER_PID=$!
cd ..

print_info "Server started with PID: $SERVER_PID"

# Wait for server to be ready (check port 8080)
print_info "Waiting for server to be ready..."
for i in {1..30}; do
    if curl -s http://localhost:8080/health &>/dev/null || nc -z localhost 8080 2>/dev/null; then
        print_success "Server is ready!"
        break
    fi
    if [ $i -eq 30 ]; then
        print_error "Server failed to start within 30 seconds"
        exit 1
    fi
    sleep 1
done

# Initialize counters
TOTAL_TESTS=${#TEST_CASES[@]}
SUCCESSFUL_TESTS=0
FAILED_TESTS=0

# Create summary file with absolute path
SUMMARY_FILE="$(pwd)/${RUN_OUTPUT_DIR}/execution_summary.txt"
echo "Test Case Execution Summary (Parallel)" > "$SUMMARY_FILE"
echo "Started: $(date)" >> "$SUMMARY_FILE"
echo "Server directory: $DIRECTORY" >> "$SUMMARY_FILE"
echo "Total test cases: $TOTAL_TESTS" >> "$SUMMARY_FILE"
echo "Max concurrent jobs: $MAX_CONCURRENT_JOBS" >> "$SUMMARY_FILE"
echo "===========================================" >> "$SUMMARY_FILE"
echo >> "$SUMMARY_FILE"

# Function to safely update summary file
update_summary() {
    local message="$1"
    # Simple append operation - should be atomic for small writes
    echo "$message" >> "$SUMMARY_FILE"
}

# Function to run a single test case
run_test_case() {
    local test_case_file="$1"
    local test_case_name=$(basename "$test_case_file" .json)
    local output_file="$(pwd)/${RUN_OUTPUT_DIR}/${test_case_name}_output.txt"
    local error_file="$(pwd)/${RUN_OUTPUT_DIR}/${test_case_name}_error.txt"
    local status_file="$(pwd)/${RUN_OUTPUT_DIR}/${test_case_name}_status.txt"
    
    echo -e "${YELLOW}Running: $test_case_name${NC}"
    
    # Record start time
    local start_time=$(date +%s)
    
    # Update summary with start info
    update_summary "Test case: $test_case_name"
    update_summary "Started: $(date)"
    
    # Run the CLI command and capture both stdout and stderr
    # Change to cli directory to run the command
    cd cli
    if uv run cli_mcp_client --model anthropic --test-case "../$test_case_file" --server http://localhost:8080/mcp/ > "$output_file" 2> "$error_file"; then
        local end_time=$(date +%s)
        local duration=$((end_time - start_time))
        
        echo -e "${GREEN}✓ $test_case_name completed successfully (${duration}s)${NC}"
        echo "SUCCESS" > "$status_file"
        
        update_summary "Status: SUCCESS"
        update_summary "Duration: ${duration}s"
        update_summary "Output file: ${test_case_name}_output.txt"
        
        # If error file is empty, remove it
        if [ ! -s "$error_file" ]; then
            rm "$error_file"
        else
            update_summary "Error file: ${test_case_name}_error.txt"
        fi
    else
        local end_time=$(date +%s)
        local duration=$((end_time - start_time))
        local exit_code=$?
        
        echo -e "${RED}✗ $test_case_name failed (${duration}s, exit code: $exit_code)${NC}"
        echo "FAILED:$exit_code" > "$status_file"
        
        update_summary "Status: FAILED"
        update_summary "Duration: ${duration}s"
        update_summary "Exit code: $exit_code"
        update_summary "Output file: ${test_case_name}_output.txt"
        update_summary "Error file: ${test_case_name}_error.txt"
    fi
    cd ..
    
    update_summary "Completed: $(date)"
    update_summary "---"
}

# Function to wait for a job slot to become available
wait_for_job_slot() {
    while [ $(jobs -r | wc -l) -ge $MAX_CONCURRENT_JOBS ]; do
        sleep 0.1
    done
}

# Function to wait for all jobs to complete
wait_for_all_jobs() {
    while [ $(jobs -r | wc -l) -gt 0 ]; do
        local running_jobs=$(jobs -r | wc -l)
        sleep 0.5
        print_info "Waiting for $running_jobs jobs to complete..."
    done
}

# Run all test cases in parallel
print_info "Starting parallel execution of all test cases..."
echo

for test_case in "${TEST_CASES[@]}"; do
    wait_for_job_slot
    run_test_case "$test_case" &
done

# Wait for all background jobs to complete
print_info "All test cases started. Waiting for completion..."
wait_for_all_jobs

# Count results from status files
print_info "Collecting results..."
for test_case in "${TEST_CASES[@]}"; do
    test_case_name=$(basename "$test_case" .json)
    status_file="${RUN_OUTPUT_DIR}/${test_case_name}_status.txt"
    
    if [ -f "$status_file" ]; then
        status=$(cat "$status_file")
        if [[ "$status" == "SUCCESS" ]]; then
            ((SUCCESSFUL_TESTS++))
        else
            ((FAILED_TESTS++))
        fi
        # Clean up status file
        rm "$status_file"
    else
        print_warning "Status file not found for $test_case_name"
        ((FAILED_TESTS++))
    fi
done

# Final summary
print_info "=== Execution Complete ==="
echo "Total test cases: $TOTAL_TESTS"
echo -e "Successful: ${GREEN}$SUCCESSFUL_TESTS${NC}"
echo -e "Failed: ${RED}$FAILED_TESTS${NC}"
echo "Output directory: $RUN_OUTPUT_DIR"

# Update summary file
update_summary ""
update_summary "==========================================="
update_summary "Execution completed: $(date)"
update_summary "Total test cases: $TOTAL_TESTS"
update_summary "Successful: $SUCCESSFUL_TESTS"
update_summary "Failed: $FAILED_TESTS"

# Summary file completed

echo
print_info "Summary saved to: $SUMMARY_FILE"

# Server cleanup will be handled by the trap
print_info "Test case execution completed for '$DIRECTORY'"

# Exit with error code if any tests failed
if [ $FAILED_TESTS -gt 0 ]; then
    exit 1
fi 
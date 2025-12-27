#!/bin/bash

# Implement Tool Wrapper Script
# Wrapper for the implement_tool CLI command
# Usage: ./implement-tool.sh <tool-json-path> [app-py-path] [additional-args]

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

# Function to derive app.py path from tool JSON path
derive_app_py_path() {
    local tool_path="$1"
    local tool_dir=$(dirname "$tool_path")
    local agent_dir=$(dirname "$tool_dir")
    echo "$agent_dir/src/app.py"
}

# Parse command line arguments
TOOL_JSON_PATH=""
APP_PY_PATH=""
ADDITIONAL_ARGS=()

while [[ $# -gt 0 ]]; do
    case $1 in
        --verbose|-v|--dry-run|--project-root|--claude-path|--no-skip-permissions)
            # These are CLI options for implement_tool, pass them through
            ADDITIONAL_ARGS+=("$1")
            if [[ $2 && $2 != --* && $1 != "--verbose" && $1 != "-v" && $1 != "--dry-run" && $1 != "--no-skip-permissions" ]]; then
                ADDITIONAL_ARGS+=("$2")
                shift 2
            else
                shift
            fi
            ;;
        --help|-h)
            # Show help and exit
            echo "Implement Tool Wrapper Script"
            echo ""
            echo "Usage: $0 <tool-json-path> [app-py-path] [OPTIONS]"
            echo ""
            echo "Arguments:"
            echo "  tool-json-path    Path to tool JSON definition file (e.g., external_healthcare2_agent/tools/Get_Claims_EOB.json)"
            echo "  app-py-path       Optional path to target app.py file. If not provided, will be auto-derived"
            echo "                    from tool path (e.g., tools/Tool.json -> src/app.py)"
            echo ""
            echo "Options:"
            echo "  -v, --verbose           Enable verbose output"
            echo "  --dry-run               Show what would be executed without running commands"
            echo "  --project-root DIR      Override project root directory"
            echo "  --claude-path PATH      Path to Claude CLI executable"
            echo "  --no-skip-permissions   Don't add --dangerously-skip-permissions to Claude"
            echo "  -h, --help              Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0 external_healthcare2_agent/tools/Get_Claims_EOB.json"
            echo "  $0 external_healthcare2_agent/tools/Get_Claims_EOB.json external_healthcare2_agent/src/app.py"
            echo "  $0 --verbose external_healthcare2_agent/tools/Get_Claims_EOB.json"
            echo "  $0 --dry-run external_healthcare2_agent/tools/Get_Claims_EOB.json"
            exit 0
            ;;
        *)
            # Positional arguments - should be tool_json_path and app_py_path
            if [[ -z "$TOOL_JSON_PATH" ]]; then
                TOOL_JSON_PATH="$1"
            elif [[ -z "$APP_PY_PATH" ]]; then
                APP_PY_PATH="$1"
            else
                print_error "Too many positional arguments provided."
                print_info "Expected: <tool-json-path> <app-py-path>"
                exit 1
            fi
            shift
            ;;
    esac
done

# Check if required arguments are provided
if [[ -z "$TOOL_JSON_PATH" ]]; then
    print_error "Usage: $0 <tool-json-path> [app-py-path] [OPTIONS]"
    print_info ""
    print_info "Arguments:"
    print_info "  tool-json-path    Path to tool JSON definition file"
    print_info "  app-py-path       Optional path to target app.py file (auto-derived if not provided)"
    print_info ""
    print_info "Examples:"
    print_info "  $0 external_healthcare2_agent/tools/Get_Claims_EOB.json"
    print_info "  $0 external_healthcare2_agent/tools/Get_Claims_EOB.json external_healthcare2_agent/src/app.py"
    print_info "  $0 --verbose external_healthcare2_agent/tools/Get_Claims_EOB.json"
    print_info ""
    print_info "Use --help for more options"
    exit 1
fi

# Auto-derive app.py path if not provided
if [[ -z "$APP_PY_PATH" ]]; then
    APP_PY_PATH=$(derive_app_py_path "$TOOL_JSON_PATH")
    print_info "Auto-derived app.py path: $APP_PY_PATH"
fi

# Check if tool JSON file exists
if [ ! -f "$TOOL_JSON_PATH" ]; then
    print_error "Tool JSON file '$TOOL_JSON_PATH' does not exist"
    exit 1
fi

# Check if app.py file exists
if [ ! -f "$APP_PY_PATH" ]; then
    print_error "Target app.py file '$APP_PY_PATH' does not exist"
    exit 1
fi

# Check if testcase-workflow-cli directory exists
if [ ! -d "testcase-workflow-cli" ]; then
    print_error "testcase-workflow-cli directory does not exist. Make sure you're running from project root."
    exit 1
fi

print_info "Starting tool implementation for '$TOOL_JSON_PATH' -> '$APP_PY_PATH'"

# Check if uv is available
if ! command -v uv &> /dev/null; then
    print_error "uv is not installed or not in PATH"
    exit 1
fi

# Run the implement_tool CLI
print_info "Running implement_tool CLI..."

# Convert to absolute paths before changing directory
TOOL_JSON_ABS_PATH=$(realpath "$TOOL_JSON_PATH")
APP_PY_ABS_PATH=$(realpath "$APP_PY_PATH")

cd testcase-workflow-cli

# Build the complete command with absolute paths
CLI_COMMAND="uv run implement_tool \"$TOOL_JSON_ABS_PATH\" \"$APP_PY_ABS_PATH\""

# Add additional arguments
if [[ ${#ADDITIONAL_ARGS[@]} -gt 0 ]]; then
    # Properly quote arguments that might contain spaces
    for arg in "${ADDITIONAL_ARGS[@]}"; do
        CLI_COMMAND="$CLI_COMMAND \"$arg\""
    done
fi

print_info "Executing: $CLI_COMMAND"

if eval $CLI_COMMAND; then
    print_success "Tool implementation completed successfully!"
    CLI_EXIT_CODE=0
else
    print_error "Tool implementation failed!"
    CLI_EXIT_CODE=1
fi

cd ..

print_info "Tool implementation wrapper completed"

# Show expected output locations
if [ $CLI_EXIT_CODE -eq 0 ]; then
    TOOL_NAME=$(basename "$TOOL_JSON_ABS_PATH" .json)
    AGENT_DIR=$(dirname "$(dirname "$TOOL_JSON_ABS_PATH")")
    IMPLEMENTATION_JSON="$AGENT_DIR/test_cases/$TOOL_NAME-implementation.json"
    
    print_success "Generated files:"
    print_success "  • Modified: $APP_PY_ABS_PATH"
    print_success "  • Status JSON: $IMPLEMENTATION_JSON"
fi

exit $CLI_EXIT_CODE 
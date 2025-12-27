#!/bin/bash

# STANDARD PREAMBLE: BEGIN (do not edit)

set -euo pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
source "${SCRIPT_DIR}/../common.sh"

# STANDARD PREAMBLE: END (do not edit)

usage() {
    show_help_header "run-local.sh" "Run TBox Runner locally with a test case"
    echo ""
    echo "Usage:"
    echo "  $0 [OPTIONS] <test_case.json>"
    echo ""
    echo "Arguments:"
    echo "  test_case.json    Path to test case JSON file (default: tbox_runner/example_test_case.json)"
    echo ""
    echo "Options:"
    echo "  -c, --config              Config type: 'toloka_mlhub' or 'ms_llm_proxy' (default: toloka_mlhub)"
    echo "  -m, --monday              Monday subitem ID (required for toloka_mlhub)"
    echo "  -p, --project             Project ID (required for toloka_mlhub)"
    echo "  -v, --verbose             Enable verbose logging"
    echo "  --use-local-tbox-lib      Use local thinkingbox library (clones if missing)"
    echo "  -h, --help                Show this help message"
    echo ""
    echo "Environment Variables:"
    echo "  MLHUB_JWT_SECRET_KEY           Secret key for MLHub JWT generation (required for toloka_mlhub)"
    echo "                                 See: https://portal.azure.com/#@toloka.ai/asset/Microsoft_Azure_KeyVault/Secret/https://ml-infra-shared-vlt.vault.azure.net/secrets/mlhub-jwt-secret/3514c1ef370140b6ae68418b80a104ea"
    echo "  MS_LLM_PROXY_JWT_SECRET_KEY    Secret key for MS LLM Proxy JWT generation (required for ms_llm_proxy)"
    echo ""
    echo "Examples:"
    echo "  # Run with example test case using toloka_mlhub config"
    echo "  $0 --config toloka_mlhub --monday 9920990026 --project orchestration_in_thinking_box"
    echo ""
    echo "  # Run with custom test case using ms_llm_proxy config"
    echo "  $0 --config ms_llm_proxy tbox_runner/my_test_case.json"
    echo ""
    echo "  # Run with local thinkingbox library for development"
    echo "  $0 --use-local-tbox-lib --config toloka_mlhub --monday 9920990026 --project my_project"
    echo ""
    echo "  # Run with verbose logging"
    echo "  $0 --verbose --config toloka_mlhub --monday 9920990026 --project my_project tbox_runner/example_test_case.json"
    echo ""
}

# Default values
CONFIG="toloka_mlhub"
VERBOSE=0
MONDAY_SUBITEM_ID=""
PROJECT_ID=""
TEST_CASE_FILE=""
USE_LOCAL_TBOX_LIB=0

# Parse arguments
POSITIONAL_ARGS=()

while [[ $# -gt 0 ]]; do
    case $1 in
        -c|--config)
            CONFIG="$2"
            shift 2
            ;;
        -m|--monday)
            MONDAY_SUBITEM_ID="$2"
            shift 2
            ;;
        -p|--project)
            PROJECT_ID="$2"
            shift 2
            ;;
        -v|--verbose)
            VERBOSE=1
            shift
            ;;
        --use-local-tbox-lib)
            USE_LOCAL_TBOX_LIB=1
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        -*|--*)
            print_error "Unknown option $1"
            usage
            exit 1
            ;;
        *)
            POSITIONAL_ARGS+=("$1")
            shift
            ;;
    esac
done

# Restore positional parameters
if [[ ${#POSITIONAL_ARGS[@]} -gt 0 ]]; then
    set -- "${POSITIONAL_ARGS[@]}"
else
    set --
fi

# Validate config type
if [[ "$CONFIG" != "toloka_mlhub" ]] && [[ "$CONFIG" != "ms_llm_proxy" ]]; then
    print_error "Invalid config type: $CONFIG. Must be 'toloka_mlhub' or 'ms_llm_proxy'"
    usage
    exit 1
fi

# Check for test case file
if [[ "${#POSITIONAL_ARGS[@]}" -eq 0 ]]; then
    TEST_CASE_FILE="${REPO_DIR}/tbox_runner/example_test_case.json"
    print_info "No test case file specified, using default: example_test_case.json"
elif [[ "${#POSITIONAL_ARGS[@]}" -eq 1 ]]; then
    TEST_CASE_FILE="${POSITIONAL_ARGS[0]}"
    # Convert relative path to absolute path if needed
    if [[ "$TEST_CASE_FILE" != /* ]]; then
        # If it's a relative path, make it relative to REPO_DIR
        TEST_CASE_FILE="${REPO_DIR}/${TEST_CASE_FILE}"
    fi
else
    print_error "Too many positional arguments"
    usage
    exit 1
fi

# Check if test case file exists
if [[ ! -f "$TEST_CASE_FILE" ]]; then
    print_error "Test case file not found: $TEST_CASE_FILE"
    exit 1
fi

# Validate requirements based on config type
if [[ "$CONFIG" == "toloka_mlhub" ]]; then
    if [[ -z "$MONDAY_SUBITEM_ID" ]] || [[ -z "$PROJECT_ID" ]]; then
        print_error "For toloka_mlhub config, both --monday and --project are required"
        usage
        exit 1
    fi
    
    if [[ -z "${MLHUB_JWT_SECRET_KEY:-}" ]]; then
        print_error "MLHUB_JWT_SECRET_KEY environment variable is required for toloka_mlhub config"
        exit 1
    fi
elif [[ "$CONFIG" == "ms_llm_proxy" ]]; then
    if [[ -z "${MS_LLM_PROXY_JWT_SECRET_KEY:-}" ]]; then
        print_error "MS_LLM_PROXY_JWT_SECRET_KEY environment variable is required for ms_llm_proxy config"
        exit 1
    fi
fi

# Navigate to tbox_runner directory
TBOX_RUNNER_DIR="${REPO_DIR}/tbox_runner"
cd "$TBOX_RUNNER_DIR"

# Handle local thinkingbox library if requested
PYPROJECT_BACKUP=""
if [[ "$USE_LOCAL_TBOX_LIB" -eq 1 ]]; then
    print_info "Setting up local thinkingbox library..."
    
    # Check if ms-thinking-box exists
    MS_THINKING_BOX_DIR="${REPO_DIR}/ms-thinking-box"
    if [[ ! -d "$MS_THINKING_BOX_DIR" ]]; then
        print_info "Cloning thinkingbox repository..."
        cd "${REPO_DIR}"
        git clone -b toloka-proxy-mcp ssh://git@github.com/toloka-partners/ms-thinking-box.git ms-thinking-box || {
            print_error "Failed to clone thinkingbox repository"
            exit 1
        }
        print_success "Thinkingbox repository cloned successfully"
        cd "$TBOX_RUNNER_DIR"
    else
        print_info "Using existing ms-thinking-box directory"
    fi
    
    # Backup pyproject.toml
    PYPROJECT_BACKUP="${TBOX_RUNNER_DIR}/pyproject.toml.backup"
    cp "${TBOX_RUNNER_DIR}/pyproject.toml" "$PYPROJECT_BACKUP"
    print_info "Backed up pyproject.toml"
    
    # Modify pyproject.toml to use local thinkingbox
    sed -i.tmp 's|thinkingbox = { git = "ssh://git@github.com/toloka-partners/ms-thinking-box.git", rev="toloka-proxy-mcp"}|thinkingbox = { path = "../ms-thinking-box", editable = true }|g' "${TBOX_RUNNER_DIR}/pyproject.toml"
    rm -f "${TBOX_RUNNER_DIR}/pyproject.toml.tmp"
    print_success "Modified pyproject.toml to use local thinkingbox"
    
    # Setup cleanup trap
    cleanup_pyproject() {
        if [[ -n "$PYPROJECT_BACKUP" ]] && [[ -f "$PYPROJECT_BACKUP" ]]; then
            print_info "Restoring original pyproject.toml..."
            mv "$PYPROJECT_BACKUP" "${TBOX_RUNNER_DIR}/pyproject.toml"
            print_success "pyproject.toml restored"
        fi
    }
    trap cleanup_pyproject EXIT INT TERM
    
    # Sync dependencies with local version
    print_info "Syncing dependencies with local thinkingbox..."
    uv sync || {
        print_error "Failed to sync dependencies"
        exit 1
    }
    print_success "Dependencies synced successfully"
    print_separator
fi

print_header "🚀 TBox Runner Local Execution"
print_separator

print_info "Configuration: $CONFIG"
print_info "Test case file: $TEST_CASE_FILE"
if [[ "$CONFIG" == "toloka_mlhub" ]]; then
    print_info "Monday subitem ID: $MONDAY_SUBITEM_ID"
    print_info "Project ID: $PROJECT_ID"
fi
print_separator

# Generate API key based on config type
print_info "Generating API key for $CONFIG..."
if [[ "$CONFIG" == "toloka_mlhub" ]]; then
    # Export required environment variables
    export MLHUB_URL="https://mlhub-ext.toloka.dev"
    
    # Try to find the centralized generate-mlhub-api-key package
    # Check multiple possible locations
    MLHUB_TOOLS_DIR=""
    POSSIBLE_PATHS=(
        "${REPO_DIR}/../actions/generate-mlhub-api-key"  # If cloned side-by-side
        "${REPO_DIR}/../../actions/generate-mlhub-api-key"  # If in nested structure
    )
    
    for path in "${POSSIBLE_PATHS[@]}"; do
        if [ -d "$path" ]; then
            MLHUB_TOOLS_DIR="$path"
            print_info "Found generate-mlhub-api-key at: $MLHUB_TOOLS_DIR"
            break
        fi
    done
    
    if [ -z "$MLHUB_TOOLS_DIR" ]; then
        print_warning "Local generate-mlhub-api-key package not found"
        print_info "To use locally, clone toloka-partners/actions repository next to this repo:"
        print_info "  cd $(dirname ${REPO_DIR})"
        print_info "  git clone https://github.com/toloka-partners/actions.git"
        print_info ""
        print_info "Attempting to install from git repository..."
        
        # Install the package from git if not found locally
        uv pip install --system "git+https://github.com/toloka-partners/actions.git#subdirectory=generate-mlhub-api-key" || {
            print_error "Failed to install generate-mlhub-api-key from git"
            print_error "Please clone toloka-partners/actions repository or install manually"
            exit 1
        }
        
        # Use the installed command directly
        API_KEY_OUTPUT=$(generate-llm-api-mlhub-key --monday-subitem-id "$MONDAY_SUBITEM_ID" --project-id "$PROJECT_ID" 2>&1)
        API_KEY_EXIT_CODE=$?
    else
        # Use local version
        cd "$MLHUB_TOOLS_DIR"
        
        # Ensure dependencies are installed
        if [ ! -f "uv.lock" ] || [ "pyproject.toml" -nt "uv.lock" ]; then
            print_info "Installing mlhub tools dependencies..."
            uv sync || {
                print_error "Failed to install mlhub tools dependencies"
                exit 1
            }
        fi
        
        # Generate API key and capture both stdout and stderr
        API_KEY_OUTPUT=$(uv run generate-llm-api-mlhub-key --monday-subitem-id "$MONDAY_SUBITEM_ID" --project-id "$PROJECT_ID" 2>&1)
        API_KEY_EXIT_CODE=$?
        
        cd "${TBOX_RUNNER_DIR}"
    fi
    
    if [[ $API_KEY_EXIT_CODE -ne 0 ]]; then
        print_error "Failed to generate MLHub API key (exit code: $API_KEY_EXIT_CODE)"
        print_error "Output: $API_KEY_OUTPUT"
        exit 1
    fi
elif [[ "$CONFIG" == "ms_llm_proxy" ]]; then
    API_KEY_OUTPUT=$(uv run generate-ms-llm-proxy-jwt-key 2>&1)
    API_KEY_EXIT_CODE=$?
    
    if [[ $API_KEY_EXIT_CODE -ne 0 ]]; then
        print_error "Failed to generate MS LLM Proxy JWT key (exit code: $API_KEY_EXIT_CODE)"
        print_error "Output: $API_KEY_OUTPUT"
        exit 1
    fi
fi
# Extract API key from output
API_KEY=$(echo "$API_KEY_OUTPUT" | grep -o '<LLM_API_KEY>.*</LLM_API_KEY>' | sed 's/<LLM_API_KEY>//g' | sed 's/<\/LLM_API_KEY>//g')

if [[ -z "$API_KEY" ]]; then
    print_error "Failed to extract API key from output"
    print_error "Full output:"
    print_error "$API_KEY_OUTPUT"
    exit 1
fi

print_success "API key generated successfully"
print_separator

# Determine config file paths
CONFIG_FILE="${CONFIG}.yaml"
TEMPLATE_FILE="${CONFIG}_example.yaml"

print_info "Creating configuration file: config/$CONFIG_FILE"

# Copy template and replace API key
cp "config/$TEMPLATE_FILE" "config/$CONFIG_FILE"
sed -i.bak 's|api_key: ".*"|api_key: "'"$API_KEY"'"|g' "config/$CONFIG_FILE"
rm -f "config/$CONFIG_FILE.bak"

print_success "Configuration file created"
print_separator

# Create a temporary test case file with updated config path
TEMP_TEST_CASE="temp_test_case.json"
jq --arg config_path "config/$CONFIG_FILE" '.config_path = $config_path' "$TEST_CASE_FILE" > "$TEMP_TEST_CASE"

print_info "Test case configuration:"
echo ""
jq . "$TEMP_TEST_CASE"
echo ""
print_separator

# Run TBox Runner
print_info "Starting TBox Runner execution..."
print_separator

# Set Typesense API key for knowledge base search
# Using admin key with full read/write access
export TYPESENSE_API_KEY="${TYPESENSE_API_KEY:-xyz}"
print_info "Typesense configured with admin API key for read/write access"

if [[ "$VERBOSE" -eq 1 ]]; then
    uv run tbox-runner --verbose "$TEMP_TEST_CASE"
else
    uv run tbox-runner "$TEMP_TEST_CASE"
fi

# Cleanup
rm -f "$TEMP_TEST_CASE"

print_separator
print_success "TBox Runner execution completed"

# Show output files
if [[ -f "output.jsonl" ]]; then
    print_separator
    print_info "Output files generated:"
    echo ""
    print_info "  output.jsonl - Test execution results"
    
    # Convert JSONL to JSON for easier viewing
    if command -v jq >/dev/null 2>&1; then
        print_info "Converting JSONL to JSON..."
        jq -s '.' output.jsonl > output.json
        print_success "  output.json - JSON array format"
        
        # Calculate statistics
        print_info "Calculating statistics..."
        if uv run calculate-stats-json output.jsonl --pretty > stats.json 2>/dev/null; then
            print_success "  stats.json - Statistics summary"
            echo ""
            print_info "Statistics preview:"
            echo ""
            head -20 stats.json
        fi
        
        # Generate results.json with rubric results
        print_info "Generating results.json with rubric results..."
        if uv run generate-results-json output.json --pretty 2>/dev/null; then
            print_success "  results.json - Rubric results"
        fi
    fi
    
    if [[ -f "mcp_server.logs" ]]; then
        print_success "  mcp_server.logs - MCP server logs"
    fi
fi

print_separator
print_success "All done! ✨"


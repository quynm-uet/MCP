#!/bin/bash

# STANDARD PREAMBLE: BEGIN (do not edit)

set -euo pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )/.."
source "${SCRIPT_DIR}/common.sh"

# STANDARD PREAMBLE: END (do not edit)

usage () {
    echo 'Usage: $0 [--no-web] [--branch <branch_name>]'
    echo ''
    echo 'Options:'
    echo '  --no-web             Do not open the workflow URL in browser'
    echo '  --branch <name>      Run workflow on specified branch (default: main)'
}

# Check if gh CLI is installed
check_installed gh "https://cli.github.com/manual/installation"

# Parse arguments
OPEN_WEB=true
BRANCH="main"
POSITIONAL_ARGS=()

while [[ $# -gt 0 ]]; do
  case $1 in
    --no-web)
      OPEN_WEB=false
      shift
      ;;
    --branch)
      if [[ -z "${2:-}" ]]; then
        print_error "Option --branch requires an argument"
        usage
        exit 1
      fi
      BRANCH="$2"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    -*|--*)
      echo "Unknown option $1"
      usage
      exit 1
      ;;
    *)
      POSITIONAL_ARGS+=("$1")
      shift
      ;;
  esac
done

# Check if we have any positional arguments (we don't expect any)
if [[ ${#POSITIONAL_ARGS[@]} -gt 0 ]]; then
    print_error "This script does not accept positional arguments"
    usage
    exit 1
fi

# Generate external ID (using timestamp and random component for uniqueness)
EXTERNAL_ID="run-$(date +%Y%m%d-%H%M%S)-$$"
print_info "Generated external ID: ${CYAN}${EXTERNAL_ID}${NC}"

# Read input JSON from file
INPUT_JSON_FILE="${REPO_DIR}/scripts/tbox-runner/input_example_internal.json"
if [[ ! -f "$INPUT_JSON_FILE" ]]; then
    print_error "Input JSON file not found: $INPUT_JSON_FILE"
    exit 1
fi

print_info "Reading input JSON from: $INPUT_JSON_FILE"
INPUT_JSON=$(cat "$INPUT_JSON_FILE")

# Validate JSON syntax
if ! echo "$INPUT_JSON" | jq empty 2>/dev/null; then
    print_error "Invalid JSON syntax in $INPUT_JSON_FILE"
    exit 1
fi

print_success "Input JSON is valid"

# Trigger the workflow
print_info "Triggering workflow run-tau-bench-runner.yml on branch ${CYAN}${BRANCH}${NC}..."

if ! gh workflow run run-tbox-runner.yml \
    --field "external_id=${EXTERNAL_ID}" \
    --field "input_json=${INPUT_JSON}" \
    --ref "${BRANCH}"; then
    print_error "Failed to trigger workflow"
    exit 1
fi

print_success "Workflow triggered successfully"

# Wait for the workflow to appear in the listing
print_info "Waiting for workflow to appear in the listing..."

# Record timestamp before triggering (we already triggered, but close enough)
TRIGGER_TIME=$(date -u +%Y-%m-%dT%H:%M:%S)

MAX_RETRIES=30
RETRY_COUNT=0
WORKFLOW_URL=""

while [[ $RETRY_COUNT -lt $MAX_RETRIES ]]; do
    # Give it a moment before checking
    sleep 2
    
    # Try to find the most recent workflow run
    # Since we just triggered it, it should be the newest one
    WORKFLOW_INFO=$(gh run list \
        --workflow=run-tbox-runner.yml \
        --limit=1 \
        --json databaseId,displayTitle,url,status,conclusion,createdAt 2>/dev/null || echo "")
    
    if [[ -n "$WORKFLOW_INFO" ]]; then
        # Check if this workflow was created recently (within last 60 seconds)
        CREATED_AT=$(echo "$WORKFLOW_INFO" | jq -r '.[0].createdAt // empty')
        
        if [[ -n "$CREATED_AT" ]]; then
            # Simple check: if we got a workflow, assume it's ours since we're getting the latest one
            WORKFLOW_URL=$(echo "$WORKFLOW_INFO" | jq -r '.[0].url')
            WORKFLOW_STATUS=$(echo "$WORKFLOW_INFO" | jq -r '.[0].status')
            
            if [[ -n "$WORKFLOW_URL" && "$WORKFLOW_URL" != "null" ]]; then
                print_success "Workflow found!"
                print_info "Status: ${YELLOW}${WORKFLOW_STATUS}${NC}"
                break
            fi
        fi
    fi
    
    RETRY_COUNT=$((RETRY_COUNT + 1))
    echo -n "."
done

echo ""

if [[ -z "$WORKFLOW_URL" ]]; then
    print_error "Workflow not found after ${MAX_RETRIES} attempts"
    print_info "You can check manually with: gh run list --workflow=run-tbox-runner.yml"
    exit 1
fi

# Display workflow URL
print_separator
print_info "Branch: ${CYAN}${BRANCH}${NC}"
print_info "External ID: ${CYAN}${EXTERNAL_ID}${NC}"
print_info "Workflow URL: ${GREEN}${WORKFLOW_URL}${NC}"
print_separator

# Open in browser if requested
if [[ "$OPEN_WEB" == "true" ]]; then
    print_info "Opening workflow in browser..."
    if command -v open >/dev/null 2>&1; then
        open "$WORKFLOW_URL"
    elif command -v xdg-open >/dev/null 2>&1; then
        xdg-open "$WORKFLOW_URL"
    else
        print_warning "Could not detect browser opener command (open/xdg-open)"
        print_info "Please open manually: $WORKFLOW_URL"
    fi
fi

print_success "Done!"


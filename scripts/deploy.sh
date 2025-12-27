#!/bin/bash

# Deploy Wrapper Script
# Deploys services using ktl cloud deploy command
# Usage: ./deploy.sh [aspec-file-path] [OPTIONS]

set -e  # Exit on any error

# Get script directory for relative paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Source common functions
source "$SCRIPT_DIR/common.sh"

# Function to show help
show_help() {
    echo -e "${BLUE}Kubernetes Deploy Wrapper Script${NC}"
    echo ""
    echo "USAGE:"
    echo "    $0 [aspec-file-path] [OPTIONS]"
    echo ""
    echo "DESCRIPTION:"
    echo "    Deploys services to Kubernetes using ktl cloud deploy command."
    echo "    If no file path is provided, uses the default external mock MCP config."
    echo ""
    echo "ARGUMENTS:"
    echo "    [aspec-file-path]   Path to .aspec.groovy file (optional)"
    echo "                        Default: ops/prod/production-external-mock-mcp.aspec.groovy"
    echo ""
    echo "OPTIONS:"
    echo "    --dry-run          Show what would be deployed without actually deploying"
    echo "    --help, -h         Show this help message"
    echo ""
    echo "EXAMPLES:"
    echo "    $0"
    echo "        Deploy using default external mock MCP config"
    echo ""
    echo "    $0 ops/prod/production-external-mock-mcp.aspec.groovy"
    echo "        Deploy using specific config file"
    echo ""
    echo "    $0 mcp_servers/external_manufacturing_agent/ops/prod/production-external-manufacturing-agent.aspec.groovy"
    echo "        Deploy manufacturing agent using its specific config"
    echo ""
    echo "    $0 --dry-run"
    echo "        Show what would be deployed using default config"
    echo ""
    echo "REQUIREMENTS:"
    echo "    - ktl CLI must be installed and configured"
    echo "    - Valid Kubernetes credentials"
    echo "    - .aspec.groovy file must exist"
    echo ""
}

# Default config file
DEFAULT_ASPEC_FILE="ops/prod/production-external-mock-mcp.aspec.groovy"

# Parse arguments
ASPEC_FILE=""
DRY_RUN=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        --help|-h)
            show_help
            exit 0
            ;;
        -*)
            print_error "Unknown option $1"
            echo ""
            show_help
            exit 1
            ;;
        *)
            if [ -z "$ASPEC_FILE" ]; then
                ASPEC_FILE="$1"
            else
                print_error "Too many arguments"
                echo ""
                show_help
                exit 1
            fi
            shift
            ;;
    esac
done

# Use default if no file specified
if [ -z "$ASPEC_FILE" ]; then
    ASPEC_FILE="$DEFAULT_ASPEC_FILE"
    print_info "Using default config file: $ASPEC_FILE"
fi

# Check if aspec file exists
if [ ! -f "$ASPEC_FILE" ]; then
    print_error "Config file '$ASPEC_FILE' does not exist"
    exit 1
fi

# Check if ktl is available
if ! command -v ktl &> /dev/null; then
    print_error "ktl CLI is not installed or not in PATH"
    print_info "Please install ktl CLI first"
    exit 1
fi

print_info "Deploying service using config: $ASPEC_FILE"

# Prepare the command
DEPLOY_COMMAND="ktl cloud deploy $ASPEC_FILE"

if [ "$DRY_RUN" = true ]; then
    print_warning "DRY RUN MODE - Command that would be executed:"
    echo "$DEPLOY_COMMAND"
    print_info "Add --dry-run flag to ktl command if supported, or remove --dry-run from this script to execute"
    exit 0
fi

print_info "Executing: $DEPLOY_COMMAND"
print_info "Deploying to Kubernetes..."

# Execute the deployment
if $DEPLOY_COMMAND; then
    print_success "Deployment completed successfully!"
    print_info "Service deployed using config: $ASPEC_FILE"
else
    print_error "Deployment failed!"
    exit 1
fi

print_success "Deploy process completed!"

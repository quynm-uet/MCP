#!/bin/bash

# Build Test Wrapper Script
# Builds Docker image for a given directory for TEST environment, optionally pushes to TEST registry
# Usage: ./build_test.sh <directory-name> [--with-push]

set -e  # Exit on any error

# Get script directory for relative paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Source common functions
source "$SCRIPT_DIR/common.sh"

# Function to show help
show_help() {
    echo -e "${BLUE}Docker Build Test Wrapper Script${NC}"
    echo ""
    echo "USAGE:"
    echo "    $0 <directory-name> [OPTIONS]"
    echo ""
    echo "DESCRIPTION:"
    echo "    Builds Docker image for a given directory containing a Dockerfile for TEST environment."
    echo "    Optionally pushes the image to Azure TEST Container Registry (tlktestregistry)."
    echo ""
    echo "ARGUMENTS:"
    echo "    <directory-name>    Path to directory containing Dockerfile"
    echo ""
    echo "OPTIONS:"
    echo "    --with-push         Build and push image to registry with version tag"
    echo "    --platform <arch>   Target platform for build (default: linux/amd64)"
    echo "    --image-name <name> Override the default image base name"
    echo "    --help, -h          Show this help message"
    echo ""
    echo "VERSION TAGGING:"
    echo "    When using --with-push, creates version tag in format: <branch>-<timestamp>"
    echo "    - Branch name has '/' replaced with '-' for Docker compatibility"
    echo "    - Timestamp format: YYYYMMDD-HHMMSS"
    echo "    - Pushes both 'latest' and version-specific tags"
    echo ""
    echo "EXAMPLES:"
    echo "    $0 mcp_servers/external_retail_test"
    echo "        Build Docker image locally with 'latest' tag"
    echo ""
    echo "    $0 mcp_servers/external_retail_test --with-push"
    echo "        Build and push image with both 'latest' and version tags"
    echo ""
    echo "    $0 mcp_servers/external_retail_test --platform linux/arm64"
    echo "        Build image for ARM64 architecture (e.g., Apple Silicon)"
    echo ""
    echo "    $0 mcp_servers/external_retail_test --with-push --platform linux/amd64"
    echo "        Build and push image for AMD64 architecture"
    echo ""
    echo "    $0 mcp_servers/external_retail_test --image-name custom-service"
    echo "        Build image with custom base name 'custom-service'"
    echo ""
    echo "ENVIRONMENT VARIABLES:"
    echo "    AZURE_DEVOPS_TOKEN  Optional. Personal Access Token for Azure DevOps"
    echo "                        package registry authentication. If set, passed to"
    echo "                        Docker build for installing private packages."
    echo ""
    echo "REQUIREMENTS:"
    echo "    - Directory must contain a Dockerfile"
    echo "    - Docker must be installed and running"
    echo "    - For --with-push: Azure CLI must be installed and logged in"
    echo ""
}

# Parse arguments
DIRECTORY=""
WITH_PUSH=false
PLATFORM="linux/amd64"
CUSTOM_IMAGE_NAME=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --with-push)
            WITH_PUSH=true
            shift
            ;;
        --platform)
            PLATFORM="$2"
            if [ -z "$PLATFORM" ]; then
                print_error "--platform requires a value (e.g., linux/amd64, linux/arm64)"
                exit 1
            fi
            shift 2
            ;;
        --image-name)
            CUSTOM_IMAGE_NAME="$2"
            if [ -z "$CUSTOM_IMAGE_NAME" ]; then
                print_error "--image-name requires a value"
                exit 1
            fi
            shift 2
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
            if [ -z "$DIRECTORY" ]; then
                DIRECTORY="$1"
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

# Check if directory argument is provided
if [ -z "$DIRECTORY" ]; then
    print_error "Directory argument is required"
    echo ""
    show_help
    exit 1
fi

# Check if directory exists
if [ ! -d "$DIRECTORY" ]; then
    print_error "Directory '$DIRECTORY' does not exist"
    exit 1
fi

# Check if directory has Dockerfile
if [ ! -f "$DIRECTORY/Dockerfile" ]; then
    print_error "Directory '$DIRECTORY' does not contain Dockerfile"
    exit 1
fi

# Extract image name from directory path or use custom name
# Convert path like "mcp_servers/external_retail_test" to "external-retail-test-mock-tool"
if [ -n "$CUSTOM_IMAGE_NAME" ]; then
    IMAGE_BASE_NAME="$CUSTOM_IMAGE_NAME"
else
    DIRECTORY_NAME=$(basename "$DIRECTORY")
    IMAGE_BASE_NAME="${DIRECTORY_NAME//_/-}-mock-tool"
fi
REGISTRY="tlktestregistry.azurecr.io"
IMAGE_NAME="$REGISTRY/$IMAGE_BASE_NAME"

print_info "Building Docker image for TEST environment for '$DIRECTORY'"
print_info "Image name: $IMAGE_NAME"
print_info "Target platform: $PLATFORM"

# Check if docker is available
if ! command -v docker &> /dev/null; then
    print_error "docker is not installed or not in PATH"
    exit 1
fi

# Check if the server depends on mcp_core
NEEDS_MCP_CORE=false
if [ -f "$DIRECTORY/pyproject.toml" ] && grep -q "mcp_core" "$DIRECTORY/pyproject.toml"; then
    NEEDS_MCP_CORE=true
    print_info "Detected mcp_core dependency - building from project root"
fi

# Generate version tag if pushing
VERSION_TAG=""
if [ "$WITH_PUSH" = true ]; then
    # Get current git branch
    GIT_BRANCH=$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo "unknown")
    
    # Generate timestamp (format: YYYYMMDD-HHMMSS)
    TIMESTAMP=$(date +"%Y%m%d-%H%M%S")
    
    # Replace "/" with "-" in branch name for Docker tag compatibility
    CLEAN_BRANCH="${GIT_BRANCH//\//-}"
    
    # Create version tag
    VERSION_TAG="$CLEAN_BRANCH-$TIMESTAMP"
    
    print_info "Generated version tag: $VERSION_TAG"
fi

# Build Docker image with tags
print_info "Building Docker image..."

# Determine build context and dockerfile path
if [ "$NEEDS_MCP_CORE" = true ]; then
    # Build from project root with dockerfile in subdirectory
    BUILD_CONTEXT="."
    DOCKERFILE_PATH="$DIRECTORY/Dockerfile"
else
    # Build from server directory
    BUILD_CONTEXT="$DIRECTORY"
    DOCKERFILE_PATH="$DIRECTORY/Dockerfile"
fi

# Prepare build args
BUILD_ARGS=""
if [ -n "$AZURE_DEVOPS_TOKEN" ]; then
    BUILD_ARGS="--build-arg AZURE_DEVOPS_TOKEN=$AZURE_DEVOPS_TOKEN"
    print_info "Using AZURE_DEVOPS_TOKEN for private package registry authentication"
fi

if [ "$WITH_PUSH" = true ]; then
    # Build with both latest and version tags
    docker build --platform "$PLATFORM" $BUILD_ARGS -f "$DOCKERFILE_PATH" "$BUILD_CONTEXT" -t "$IMAGE_NAME:latest" -t "$IMAGE_NAME:$VERSION_TAG"
    print_success "Docker image built with tags: latest, $VERSION_TAG"
else
    # Build with latest tag only
    docker build --platform "$PLATFORM" $BUILD_ARGS -f "$DOCKERFILE_PATH" "$BUILD_CONTEXT" -t "$IMAGE_NAME:latest"
    print_success "Docker image built with tag: latest"
fi

# Push to registry if requested
if [ "$WITH_PUSH" = true ]; then
    print_info "Pushing Docker image to registry..."
    
    # Check if Azure CLI is available
    if ! command -v az &> /dev/null; then
        print_error "Azure CLI (az) is not installed or not in PATH"
        print_info "Please install Azure CLI and run 'az login' first"
        exit 1
    fi
    
    # Login to Azure TEST Container Registry
    print_info "Logging in to Azure TEST Container Registry..."
    az acr login --name tlktestregistry
    
    # Push both tags
    print_info "Pushing image with tag: latest"
    docker push "$IMAGE_NAME:latest"
    
    print_info "Pushing image with tag: $VERSION_TAG"
    docker push "$IMAGE_NAME:$VERSION_TAG"
    
    print_success "Docker image pushed successfully to TEST registry!"
    print_info "Available tags:"
    print_info "  - $IMAGE_NAME:latest"
    print_info "  - $IMAGE_NAME:$VERSION_TAG"
else
    print_success "Docker build completed for TEST environment!"
    print_info "Built image: $IMAGE_NAME:latest"
    print_info "To push to TEST registry, run with --with-push flag"
fi

print_success "Build process completed for '$DIRECTORY' (TEST environment)"

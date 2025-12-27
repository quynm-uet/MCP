#!/bin/bash

# Build Wrapper Script
# Builds Docker image and pushes to registry
# Usage: ./build.sh [--skip-push]

set -e  # Exit on any error

# Get script directory for relative paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Source common functions
source "$SCRIPT_DIR/common.sh"

# Function to show help
show_help() {
    echo -e "${BLUE}Docker Build Wrapper Script${NC}"
    echo ""
    echo "USAGE:"
    echo "    $0 [OPTIONS]"
    echo ""
    echo "DESCRIPTION:"
    echo "    Builds Docker image for external_retail_server_v3."
    echo "    By default, pushes the image to Azure Container Registry."
    echo ""
    echo "OPTIONS:"
    echo "    --skip-push         Build only, do not push to registry"
    echo "    --platform <arch>   Target platform for build (default: linux/amd64)"
    echo "    --image-name <name> Override the default image base name"
    echo "    --help, -h          Show this help message"
    echo ""
    echo "VERSION TAGGING:"
    echo "    By default, creates version tag in format: <branch>-<timestamp>"
    echo "    - Branch name has '/' replaced with '-' for Docker compatibility"
    echo "    - Timestamp format: YYYYMMDD-HHMMSS"
    echo "    - Pushes both 'latest' and version-specific tags"
    echo ""
    echo "EXAMPLES:"
    echo "    $0"
    echo "        Build and push Docker image with 'latest' and version tags"
    echo ""
    echo "    $0 --skip-push"
    echo "        Build Docker image locally with 'latest' tag only"
    echo ""
    echo "    $0 --platform linux/arm64"
    echo "        Build and push image for ARM64 architecture (e.g., Apple Silicon)"
    echo ""
    echo "    $0 --skip-push --platform linux/amd64"
    echo "        Build image for AMD64 architecture without pushing"
    echo ""
    echo "    $0 --image-name custom-service"
    echo "        Build and push image with custom base name 'custom-service'"
    echo ""
    echo "ENVIRONMENT VARIABLES:"
    echo "    AZURE_DEVOPS_TOKEN  Optional. Personal Access Token for Azure DevOps"
    echo "                        package registry authentication. If set, passed to"
    echo "                        Docker build for installing private packages."
    echo ""
    echo "REQUIREMENTS:"
    echo "    - Docker must be installed and running"
    echo "    - Azure CLI must be installed and logged in (for push)"
    echo ""
}

# Parse arguments
DIRECTORY="mcp_servers/external_retail_server_v3"
WITH_PUSH=true
PLATFORM="linux/amd64"
CUSTOM_IMAGE_NAME=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --skip-push)
            WITH_PUSH=false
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
            print_error "Unknown argument: $1"
            echo ""
            show_help
            exit 1
            ;;
    esac
done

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
REGISTRY="tlkprodregistry.azurecr.io"
IMAGE_NAME="$REGISTRY/$IMAGE_BASE_NAME"

print_info "Building Docker image for '$DIRECTORY'"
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
    
    # Generate timestamp in UTC (format: YYYYMMDD-HHMMSS)
    TIMESTAMP=$(TZ=UTC date +"%Y%m%d-%H%M%S")
    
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
    
    # Login to Azure Container Registry
    print_info "Logging in to Azure Container Registry..."
    az acr login --name tlkprodregistry
    
    # Push both tags
    print_info "Pushing image with tag: latest"
    docker push "$IMAGE_NAME:latest"
    
    print_info "Pushing image with tag: $VERSION_TAG"
    docker push "$IMAGE_NAME:$VERSION_TAG"
    
    print_success "Docker image pushed successfully!"
    print_info "Available tags:"
    print_info "  - $IMAGE_NAME:latest"
    print_info "  - $IMAGE_NAME:$VERSION_TAG"
else
    print_success "Docker build completed!"
    print_info "Built image: $IMAGE_NAME:latest"
    print_info "To push to registry, run without --skip-push flag"
fi

print_success "Build process completed!"

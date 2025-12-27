#!/bin/bash
set -e # Exit on error

# Get script directory for relative paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Source common functions
source "$SCRIPT_DIR/../common.sh"

usage() {
    echo "Usage: $0"
    echo ""
    echo "Build and deploy auth-jwt-validator Docker image to Azure Container Registry (Production)"
    echo ""
    echo "This script will:"
    echo "  1. Build the Docker image with linux/amd64 architecture"
    echo "  2. Tag the image with both 'latest' and version tags"
    echo "  3. Push the image to the production Azure Container Registry"
    echo ""
    echo "Options:"
    echo "  -h, --help              Show this help message"
    echo ""
    echo "Environment Variables:"
    echo "  No additional environment variables required"
    echo ""
    echo "Examples:"
    echo "  $0                      # Build and deploy auth-jwt-validator to production registry"
}

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            usage
            exit 0
            ;;
        -*)
            echo "Unknown option $1"
            usage
            exit 1
            ;;
        *)
            echo "Error: Unexpected positional argument '$1'"
            usage
            exit 1
            ;;
    esac
done

# Production registry only
REGISTRY_NAME="tlkprodregistry"

# Set image name
IMAGE_NAME="ms-llm-proxy-auth-jwt-validator"

# Set paths
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
SERVICE_DIR="$PROJECT_ROOT/ms-llm-proxy/auth-jwt-validator"

# Check if service directory exists
if [[ ! -d "$SERVICE_DIR" ]]; then
    print_error "Service directory not found: $SERVICE_DIR"
    exit 1
fi

# Check if Dockerfile exists
if [[ ! -f "$SERVICE_DIR/Dockerfile" ]]; then
    print_error "Dockerfile not found: $SERVICE_DIR/Dockerfile"
    exit 1
fi

# Generate the version tag
VERSION_TAG=$(generate_version_tag)
print_info "Generated version tag: $VERSION_TAG"

# Build the image with linux/amd64 architecture
print_info "Building $IMAGE_NAME image with linux/amd64 architecture for production deployment..."

# Change to service directory for build context
cd "$SERVICE_DIR"

# Build Docker image
print_info "Building Docker image..."
docker build --platform linux/amd64 -t "$IMAGE_NAME:latest" .

if [[ $? -ne 0 ]]; then
    print_error "Failed to build Docker image"
    exit 1
fi

print_success "Image built successfully"

# Verify the image exists
print_info "Verifying image exists..."
if ! docker image inspect "$IMAGE_NAME:latest" > /dev/null 2>&1; then
    print_error "Image $IMAGE_NAME:latest not found"
    exit 1
fi

# Get image architecture
ARCH_INFO=$(docker inspect "$IMAGE_NAME:latest" --format='{{.Architecture}}' 2>/dev/null || echo "unknown")
print_info "Image architecture: $ARCH_INFO"

if [[ "$ARCH_INFO" != "amd64" ]]; then
    print_warning "Image architecture is not amd64. This may cause issues in deployment."
    print_warning "Expected: amd64, Found: $ARCH_INFO"
    # Continue anyway but warn the user
fi

# Azure login
print_info "Logging into Azure..."
az login

# Azure Container Registry login
print_info "Logging into Azure Container Registry: $REGISTRY_NAME (production)"
az acr login -n "$REGISTRY_NAME"

# Tag and push images
LOCAL_IMAGE="${IMAGE_NAME}:latest"
REMOTE_REGISTRY="${REGISTRY_NAME}.azurecr.io"
REMOTE_IMAGE_LATEST="${REMOTE_REGISTRY}/${IMAGE_NAME}:latest"
REMOTE_IMAGE_VERSION="${REMOTE_REGISTRY}/${IMAGE_NAME}:${VERSION_TAG}"

print_info "Tagging and pushing images..."
print_info "Local image: $LOCAL_IMAGE (architecture: $ARCH_INFO)"
print_info "Remote latest: $REMOTE_IMAGE_LATEST"
print_info "Remote version: $REMOTE_IMAGE_VERSION"

# Tag the local image for remote registry
docker tag "$LOCAL_IMAGE" "$REMOTE_IMAGE_LATEST"
docker tag "$LOCAL_IMAGE" "$REMOTE_IMAGE_VERSION"

# Push both tags
print_info "Pushing latest tag..."
docker push "$REMOTE_IMAGE_LATEST"

print_info "Pushing version tag..."
docker push "$REMOTE_IMAGE_VERSION"

print_success "Successfully deployed $IMAGE_NAME to Azure Container Registry!"
print_info "   Architecture: $ARCH_INFO"
print_info "   Azure Latest: $REMOTE_IMAGE_LATEST"
print_info "   Azure Version: $REMOTE_IMAGE_VERSION"

# Print deployment information
print_separator
print_header "Deployment Information"
echo ""
print_info "Service: ms-llm-proxy-auth-jwt-validator"
print_info "Registry: $REMOTE_REGISTRY"
print_info "Images:"
echo "  - $REMOTE_IMAGE_LATEST"
echo "  - $REMOTE_IMAGE_VERSION"
echo ""
print_info "To run the container locally:"
echo "  docker run -d --name jwt-validator -p 8080:8080 \\"
echo "    -e JWT_SECRET='your-secret-key' \\"
echo "    -e ALLOWED_SCOPES='mscopilot,admin' \\"
echo "    $REMOTE_IMAGE_LATEST"
echo ""
print_info "To deploy to Kubernetes/ACI, use one of the above image URLs"
print_separator

#!/bin/bash

# STANDARD PREAMBLE: BEGIN (do not edit)

set -euo pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
source "${SCRIPT_DIR}/common.sh"

# STANDARD PREAMBLE: END (do not edit)

DEFAULT_TYPESENSE_IMAGE="typesense/typesense:29.0"
DEFAULT_TYPESENSE_HOST_PORT="8108"
DEFAULT_TYPESENSE_CONTAINER_PORT="8108"
DEFAULT_TYPESENSE_CONTAINER_NAME="typesense"
DEFAULT_TYPESENSE_DATA_DIR_NAME="temporary_files/typesense-data1"
DEFAULT_TYPESENSE_ENABLE_CORS="true"
DEFAULT_TYPESENSE_DETACH="false"

usage() {
    show_help_header "run-typesense.sh" "Run a local Typesense instance in Docker"

    echo "Usage:"
    echo "  $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  --port <port>           Host port to expose Typesense on (default: ${DEFAULT_TYPESENSE_HOST_PORT})"
    echo "  --data-dir <path>       Directory to store Typesense data (default: <repo>/${DEFAULT_TYPESENSE_DATA_DIR_NAME})"
    echo "  --api-key <key>         Typesense API key (default: TYPESENSE_API_KEY env var, or 'Fake')"
    echo "  --image <image:tag>     Docker image to run (default: ${DEFAULT_TYPESENSE_IMAGE})"
    echo "  --name <container>      Docker container name (default: ${DEFAULT_TYPESENSE_CONTAINER_NAME})"
    echo "  --detach                Run container in background"
    echo "  --no-cors               Disable CORS (by default it's enabled)"
    echo "  --help, -h              Show this help message"
    echo ""
    echo "Environment variables (alternatives to flags):"
    echo "  TYPESENSE_PORT          Same as --port"
    echo "  TYPESENSE_DATA_DIR      Same as --data-dir"
    echo "  TYPESENSE_API_KEY       Same as --api-key"
    echo "  TYPESENSE_IMAGE         Same as --image"
    echo "  TYPESENSE_CONTAINER     Same as --name"
    echo "  TYPESENSE_ENABLE_CORS   'true' or 'false' (default: ${DEFAULT_TYPESENSE_ENABLE_CORS})"
    echo "  TYPESENSE_DETACH        'true' or 'false' (default: ${DEFAULT_TYPESENSE_DETACH})"
    echo ""
    echo "Examples:"
    echo "  $0"
    echo "  $0 --port 8108 --api-key Fake"
    echo "  TYPESENSE_API_KEY=Fake $0 --detach"
}

ensure_docker_available() {
    if ! check_command "docker"; then
        print_error "Docker is required but not found in PATH"
        exit 1
    fi

    if ! docker info >/dev/null 2>&1; then
        print_error "Docker is installed but not running (docker info failed)"
        exit 1
    fi
}

container_exists() {
    local name="$1"
    # Use a docker-native filter to avoid parsing/grep differences across platforms.
    [[ -n "$(docker ps -aq -f "name=^/${name}$")" ]]
}

remove_container_if_exists() {
    local name="$1"

    if container_exists "$name"; then
        print_warning "A container named '$name' already exists. Removing it first..."
        docker rm -f "$name" >/dev/null
        print_success "Removed existing container '$name'"
    fi
}

main() {
    if [[ "${#}" -eq 0 ]]; then
        :
    else
        case "${1}" in
            -h|--help)
                usage
                exit 0
                ;;
        esac
    fi

    local typesense_image="${TYPESENSE_IMAGE:-$DEFAULT_TYPESENSE_IMAGE}"
    local typesense_host_port="${TYPESENSE_PORT:-$DEFAULT_TYPESENSE_HOST_PORT}"
    local typesense_container_name="${TYPESENSE_CONTAINER:-$DEFAULT_TYPESENSE_CONTAINER_NAME}"

    local default_data_dir=""
    if [[ -n "${REPO_DIR:-}" ]]; then
        default_data_dir="${REPO_DIR}/${DEFAULT_TYPESENSE_DATA_DIR_NAME}"
    else
        default_data_dir="$(pwd)/${DEFAULT_TYPESENSE_DATA_DIR_NAME}"
    fi

    local typesense_data_dir="${TYPESENSE_DATA_DIR:-$default_data_dir}"
    local typesense_api_key="${TYPESENSE_API_KEY:-Fake}"
    local typesense_enable_cors="${TYPESENSE_ENABLE_CORS:-$DEFAULT_TYPESENSE_ENABLE_CORS}"
    local typesense_detach="${TYPESENSE_DETACH:-$DEFAULT_TYPESENSE_DETACH}"

    while [[ $# -gt 0 ]]; do
        case $1 in
            --port)
                typesense_host_port="$2"
                shift 2
                ;;
            --data-dir)
                typesense_data_dir="$2"
                shift 2
                ;;
            --api-key)
                typesense_api_key="$2"
                shift 2
                ;;
            --image)
                typesense_image="$2"
                shift 2
                ;;
            --name)
                typesense_container_name="$2"
                shift 2
                ;;
            --detach)
                typesense_detach="true"
                shift
                ;;
            --no-cors)
                typesense_enable_cors="false"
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
                print_error "Unexpected argument: $1"
                usage
                exit 1
                ;;
        esac
    done

    if ! [[ "$typesense_host_port" =~ ^[0-9]+$ ]]; then
        print_error "--port must be a number, got: $typesense_host_port"
        exit 1
    fi

    if [ "$typesense_host_port" -lt 1 ] || [ "$typesense_host_port" -gt 65535 ]; then
        print_error "--port must be between 1 and 65535, got: $typesense_host_port"
        exit 1
    fi

    ensure_docker_available

    mkdir -p "$typesense_data_dir"

    print_header "🔎 Typesense (Docker)"
    print_separator
    print_info "Image: $typesense_image"
    print_info "Container name: $typesense_container_name"
    print_info "Data dir: $typesense_data_dir"
    print_info "Port mapping: ${typesense_host_port}:${DEFAULT_TYPESENSE_CONTAINER_PORT}"
    print_info "CORS enabled: $typesense_enable_cors"
    print_info "Detach: $typesense_detach"
    print_separator

    remove_container_if_exists "$typesense_container_name"

    local docker_flags=(
        run
        --name "$typesense_container_name"
        -p "${typesense_host_port}:${DEFAULT_TYPESENSE_CONTAINER_PORT}"
        -v "${typesense_data_dir}:/data"
    )

    if [[ "$typesense_detach" == "true" ]]; then
        docker_flags+=("-d")
    fi
    docker_flags+=("--rm")

    local typesense_flags=(
        --data-dir /data
        --api-key="$typesense_api_key"
    )

    if [[ "$typesense_enable_cors" == "true" ]]; then
        typesense_flags+=("--enable-cors")
    fi

    print_tools "Starting Typesense..."
    docker "${docker_flags[@]}" "$typesense_image" "${typesense_flags[@]}"

    print_success "Typesense is running"
    print_info "Endpoint: http://localhost:${typesense_host_port}"
    print_info "API key: $typesense_api_key"

    if [[ "$typesense_detach" == "true" ]]; then
        print_info "To stop: docker stop $typesense_container_name"
    else
        print_info "Press Ctrl+C to stop"
    fi
}

main "$@"

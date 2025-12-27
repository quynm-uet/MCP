#!/bin/bash

# Common Functions Library
# Shared functions and utilities for all scripts
# Usage: source ./scripts/common.sh

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
WHITE='\033[1;37m'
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

print_tools() {
    echo -e "${CYAN}🛠️  $1${NC}"
}

print_debug() {
    echo -e "${MAGENTA}🐛 $1${NC}"
}

print_header() {
    echo -e "${WHITE}$1${NC}"
}



# Function to extract value from TOML file
# Usage: toml_get <file_path> <key_path>
# Example: toml_get "pyproject.toml" "project.spec.mcp.host"
toml_get() {
    local file="$1" path="$2"
    python3 - "$file" "$path" <<'PY'
import sys, json
file, path = sys.argv[1], sys.argv[2]

# Try tomllib first (Python 3.11+), then fall back to toml
try:
    import tomllib
    with open(file, "rb") as f:
        data = tomllib.load(f)
except ImportError:
    try:
        import toml
        data = toml.load(file)
    except ImportError:
        # If both fail, try to parse simple TOML manually
        import re
        data = {}
        with open(file, "r") as f:
            content = f.read()
        
        # Simple TOML parsing for basic cases
        lines = content.split('\n')
        current_section = data
        section_stack = [data]
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            # Section headers
            if line.startswith('[') and line.endswith(']'):
                section_name = line[1:-1]
                parts = section_name.split('.')
                current_section = data
                
                for part in parts:
                    if part not in current_section:
                        current_section[part] = {}
                    current_section = current_section[part]
                continue
            
            # Key-value pairs
            if '=' in line:
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()
                
                # Remove quotes and parse basic types
                if value.startswith('"') and value.endswith('"'):
                    value = value[1:-1]
                elif value.startswith('[') and value.endswith(']'):
                    # Simple array parsing
                    array_content = value[1:-1].strip()
                    if array_content:
                        items = [item.strip().strip('"') for item in array_content.split(',')]
                        value = items
                    else:
                        value = []
                
                current_section[key] = value

cur = data
for part in path.split("."):
    cur = cur[int(part)] if part.isdigit() else cur[part]

print(json.dumps(cur, ensure_ascii=False) if isinstance(cur,(dict,list)) else cur)
PY
}

# Function to check if command exists
# Usage: check_command <command_name>
check_command() {
    local cmd="$1"
    if ! command -v "$cmd" &> /dev/null; then
        print_error "$cmd command is not available"
        return 1
    fi
    return 0
}

# Function to check if file exists
# Usage: check_file <file_path> [description]
check_file() {
    local file="$1"
    local desc="${2:-File}"
    if [ ! -f "$file" ]; then
        print_error "$desc '$file' does not exist"
        return 1
    fi
    return 0
}

# Function to check if directory exists
# Usage: check_directory <directory_path> [description]
check_directory() {
    local dir="$1"
    local desc="${2:-Directory}"
    if [ ! -d "$dir" ]; then
        print_error "$desc '$dir' does not exist"
        return 1
    fi
    return 0
}

# Function to print separator line
print_separator() {
    echo "────────────────────────────────────────"
}

# Function to print a box around text
print_box() {
    local text="$1"
    local len=${#text}
    local border=$(printf '═%.0s' $(seq 1 $((len + 4))))
    echo "╔$border╗"
    echo "║  $text  ║"
    echo "╚$border╝"
}

# Function to show help header for scripts
# Usage: show_help_header <script_name> <description>
show_help_header() {
    local script_name="$1"
    local description="$2"
    echo -e "${BLUE}$script_name${NC}"
    echo ""
    print_info "$description"
    echo ""
}

# Example: check_installed pip "https://pip.pypa.io/en/stable/installation/"
check_installed () {
    local COMMAND="$1"
    local INSTRUCTIONS="$2"
    if ! which "$COMMAND" 1>/dev/null; then
            print_error "Not found command: ${COMMAND}. Please, install ${COMMAND}: ${INSTRUCTIONS}"
            exit 1
    fi
}

# Load environment variables from a file (ignores comment lines starting with '#')
eval_env () {
    local FILE_PATH="${1:-}"
    if [[ -z "$FILE_PATH" ]]; then
        print_error "eval_env requires a file path argument"
        return 1
    fi
    if [[ ! -f "$FILE_PATH" ]]; then
        print_warning "Env file not found: ${FILE_PATH}"
        return 0
    fi
    while IFS= read -r LINE || [[ -n "$LINE" ]]; do
        # Trim leading whitespace
        LINE="${LINE#"${LINE%%[![:space:]]*}"}"
        # Skip empty lines and comments
        [[ -z "$LINE" ]] && continue
        [[ "${LINE:0:1}" == "#" ]] && continue
        if [[ "$LINE" == export\ * ]]; then
            eval "$LINE"
        else
            export "$LINE"
        fi
    done < "$FILE_PATH"
}

# Generate version tag from git info
generate_version_tag() {
    # Check if we're in a git repository
    if ! git rev-parse --git-dir > /dev/null 2>&1; then
        echo "Error: Not in a git repository"
        exit 1
    fi
    
    # Check if we're in a detached HEAD state
    local branch_ref=$(git rev-parse --symbolic-full-name HEAD 2>/dev/null || echo "HEAD")
    local branch_name
    
    if [[ "$branch_ref" == "HEAD" ]]; then
        branch_name="detached"
    else
        # Get branch name, handling cases like origin/main or feature/branch-name
        local full_branch=$(git symbolic-ref -q --short HEAD 2>/dev/null || echo "detached")
        if [[ "$full_branch" == "detached" ]]; then
            branch_name="detached"
        else
            # Split by '/' and get first and last parts
            IFS='/' read -ra branch_parts <<< "$full_branch"
            if [[ ${#branch_parts[@]} -eq 1 ]]; then
                branch_name="${branch_parts[0]}"
            else
                local branch_folder="${branch_parts[0]}"
                local branch_last="${branch_parts[-1]}"
                branch_name="${branch_folder}-${branch_last}"
            fi
        fi
    fi
    
    # Get commit count and hash
    local revision=$(git rev-list --count HEAD 2>/dev/null || echo "0")
    local commit_sha=$(git rev-parse HEAD 2>/dev/null | cut -c1-7 || echo "unknown")
    
    # Add timestamp to ensure unique tags on rebuild
    local timestamp=$(date +%Y%m%d-%H%M%S)
    
    echo "${branch_name}.${revision}.${commit_sha}.${timestamp}"
}

if which "git" 1>/dev/null; then
    if command -v git >/dev/null 2>&1; then
        if git rev-parse --show-toplevel 1>/dev/null 2>&1; then
            REPO_DIR="$(git rev-parse --show-toplevel)"
        fi
    fi
fi
if [[ -z "${REPO_DIR+x}" ]]; then
    print_warning "Could not resolve REPO_DIR"
fi

# Auto-load environment variables from repository-level .env if present
if [[ -n "${REPO_DIR+x}" ]]; then
    DEFAULT_ENV_FILE="${REPO_DIR}/.env"
    if [[ -f "$DEFAULT_ENV_FILE" ]]; then
        eval_env "$DEFAULT_ENV_FILE"
        print_info "Loaded environment variables from ${DEFAULT_ENV_FILE}"
    fi
fi

if [ "${DEBUG:-0}" -ne "0" ]; then
        print_debug "Debug is enabled"
        set -xeuo pipefail
fi

# Check if uv is installed
check_installed uv "https://docs.astral.sh/uv/getting-started/installation/"

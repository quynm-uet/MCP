#!/bin/bash

# STANDARD PREAMBLE: BEGIN (do not edit)

set -euo pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
source "${SCRIPT_DIR}/../common.sh"

# STANDARD PREAMBLE: END (do not edit)

git config --global core.editor "code --wait"

check_installed uv "Please install uv: https://docs.astral.sh/uv/getting-started/installation/"

uv python install 3.11

cd "$REPO_DIR"

# Create venv only if pyproject.toml exists (for projects, not monorepo root)
if [ -f "pyproject.toml" ]; then
    if [ ! -d ".venv" ]; then
        print_info "Creating Python virtual environment..."
        uv venv
    fi
    source .venv/bin/activate
    
    print_info "Syncing dependencies..."
    uv sync
else
    print_info "No pyproject.toml found in root - skipping venv creation"
    print_info "This is a monorepo. Each project has its own dependencies."
fi
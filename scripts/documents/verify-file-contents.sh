#!/bin/bash
# Verify SharePoint File Contents
# This script verifies that all files in file_contents.py can be decoded

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

cd "$REPO_ROOT"

echo "Verifying SharePoint file contents..."
python3 scripts/documents/verify_file_contents.py "$@"


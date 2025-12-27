#!/bin/bash

# Release Script
# Creates a zip archive for a specified agent directory
# Usage: ./release.sh <agent-directory-name> [output-directory]

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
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

# Function to show usage
show_usage() {
    print_error "Usage: $0 <agent-directory-name> [output-directory]"
    print_info "Creates a zip archive for the specified agent directory"
    print_info ""
    print_info "Arguments:"
    print_info "  agent-directory-name    Name of the agent directory to archive"
    print_info "  output-directory        Optional: Directory to save the zip file (default: ./releases)"
    print_info ""
    print_info "Excluded files:"
    print_info "  - Files ending with -transcript.txt"
    print_info "  - Files ending with -evaluation-report.md"
    print_info "  - Files ending with -evaluation.json"
    print_info "  - Files ending with -workflow.json"
    print_info ""
    print_info "Examples:"
    print_info "  $0 external_healthcare2_agent"
    print_info "  $0 external_teleco_agent ./archives"
    print_info "  $0 example-mock-tools-server"
}

# Check if agent directory argument is provided
if [ $# -eq 0 ]; then
    show_usage
    exit 1
fi

AGENT_DIRECTORY=$1
OUTPUT_DIRECTORY=${2:-"./releases"}

# Check if agent directory exists
if [ ! -d "$AGENT_DIRECTORY" ]; then
    print_error "Agent directory '$AGENT_DIRECTORY' does not exist"
    exit 1
fi

# Check if agent directory has pyproject.toml (validation that it's a proper agent)
if [ ! -f "$AGENT_DIRECTORY/pyproject.toml" ]; then
    print_error "Directory '$AGENT_DIRECTORY' does not contain pyproject.toml"
    print_warning "This may not be a valid agent directory"
    exit 1
fi

# Create output directory if it doesn't exist
if [ ! -d "$OUTPUT_DIRECTORY" ]; then
    print_info "Creating output directory: $OUTPUT_DIRECTORY"
    mkdir -p "$OUTPUT_DIRECTORY"
fi

# Generate timestamp for the archive name
TIMESTAMP=$(date '+%Y%m%d_%H%M%S')
ARCHIVE_NAME="${AGENT_DIRECTORY}_release_${TIMESTAMP}.zip"
ARCHIVE_PATH="${OUTPUT_DIRECTORY}/${ARCHIVE_NAME}"

print_info "Creating release archive for '$AGENT_DIRECTORY'"
print_info "Archive will be saved as: $ARCHIVE_PATH"

# Check if zip command is available
if ! command -v zip &> /dev/null; then
    print_error "zip command is not installed or not in PATH"
    print_info "On macOS: zip should be available by default"
    print_info "On Ubuntu/Debian: sudo apt-get install zip"
    print_info "On RHEL/CentOS: sudo yum install zip"
    exit 1
fi

# Create the zip archive with exclusions
print_info "Creating zip archive..."
print_info "Excluding files: *-transcript.txt, *-evaluation-report.md, *-evaluation.json, *-workflow.json"

# Use zip with exclude patterns
# -r: recursive
# -q: quiet mode (less verbose)
# -x: exclude files matching patterns
if zip -r -q "$ARCHIVE_PATH" "$AGENT_DIRECTORY" \
    -x "*-transcript.txt" "*-evaluation-report.md" \
    "*-evaluation.json" "*-workflow.json" \
    "*.pyc" "__pycache__/*" ".DS_Store" \
    "$AGENT_DIRECTORY/.venv/*" "$AGENT_DIRECTORY/venv/*" \
    "$AGENT_DIRECTORY/.env" "$AGENT_DIRECTORY/.env.local"; then
    
    print_success "Archive created successfully!"
else
    print_error "Failed to create archive"
    exit 1
fi

# Get archive size
ARCHIVE_SIZE=$(du -h "$ARCHIVE_PATH" | cut -f1)
print_info "Archive size: $ARCHIVE_SIZE"

# Count excluded files for reporting
EXCLUDED_TRANSCRIPTS=$(find "$AGENT_DIRECTORY" -name "*-transcript.txt" -type f | wc -l | tr -d ' ')
EXCLUDED_REPORTS=$(find "$AGENT_DIRECTORY" -name "*-evaluation-report.md" -type f | wc -l | tr -d ' ')
EXCLUDED_EVALUATIONS=$(find "$AGENT_DIRECTORY" -name "*-evaluation.json" -type f | wc -l | tr -d ' ')
EXCLUDED_WORKFLOWS=$(find "$AGENT_DIRECTORY" -name "*-workflow.json" -type f | wc -l | tr -d ' ')

if [ "$EXCLUDED_TRANSCRIPTS" -gt 0 ] || [ "$EXCLUDED_REPORTS" -gt 0 ] || [ "$EXCLUDED_EVALUATIONS" -gt 0 ] || [ "$EXCLUDED_WORKFLOWS" -gt 0 ]; then
    print_info "Excluded files:"
    if [ "$EXCLUDED_TRANSCRIPTS" -gt 0 ]; then
        print_info "  - $EXCLUDED_TRANSCRIPTS transcript files (*-transcript.txt)"
    fi
    if [ "$EXCLUDED_REPORTS" -gt 0 ]; then
        print_info "  - $EXCLUDED_REPORTS evaluation report files (*-evaluation-report.md)"
    fi
    if [ "$EXCLUDED_EVALUATIONS" -gt 0 ]; then
        print_info "  - $EXCLUDED_EVALUATIONS evaluation files (*-evaluation.json)"
    fi
    if [ "$EXCLUDED_WORKFLOWS" -gt 0 ]; then
        print_info "  - $EXCLUDED_WORKFLOWS workflow files (*-workflow.json)"
    fi
fi

# Provide final information
print_success "Release archive created successfully!"
print_info "Archive location: $ARCHIVE_PATH"
print_info "Archive size: $ARCHIVE_SIZE"

# Optional: List contents of the archive for verification
print_info "To view archive contents, run:"
print_info "  unzip -l \"$ARCHIVE_PATH\"" 
#!/bin/bash

# STANDARD PREAMBLE: BEGIN (do not edit)

set -euo pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
source "${SCRIPT_DIR}/../common.sh"

# STANDARD PREAMBLE: END (do not edit)

usage() {
    echo "Usage: $0 [options] <input-file.xlsx|input-file.csv>"
    echo ""
    echo "Convert spreadsheet test cases to testcase JSON files."
    echo ""
    echo "Arguments:"
    echo "  <input-file>   Path to Excel (.xlsx, .xls) or CSV (.csv) file"
    echo ""
    echo "Options:"
    echo "  -s, --sheet NAME       Excel sheet name (default: first sheet)"
    echo "  -o, --output DIR       Output directory (default: ./output/testcases)"
    echo "  -h, --help             Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 example_delivery.xlsx"
    echo "  $0 example_delivery.xlsx --sheet 'Sheet2'"
    echo "  $0 data.csv --output ./testcases"
    echo ""
    echo "This script uses uv for Python environment management."
}

POSITIONAL_ARGS=()
SHEET_NAME=""
OUTPUT_DIR="./output/testcases"

while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            usage
            exit 0
            ;;
        -s|--sheet)
            SHEET_NAME="$2"
            shift
            ;;
        -o|--output)
            OUTPUT_DIR="$2"
            shift
            ;;
        -*)
            print_error "Unknown option: $1"
            usage
            exit 1
            ;;
        *)
            POSITIONAL_ARGS+=("$1")
            ;;
    esac
    shift
done

set -- "${POSITIONAL_ARGS[@]:-}"

# Check if input file provided
if [[ $# -eq 0 ]]; then
    print_error "No input file specified"
    echo ""
    usage
    exit 1
fi

INPUT_FILE="$1"

# Check if file exists
check_file "$INPUT_FILE" "Input file"

# Setup environment
setup_environment() {
    print_info "Setting up Python environment..."
    
    # Check if .venv exists in script directory
    if [ ! -d "$SCRIPT_DIR/.venv" ]; then
        print_info "Creating virtual environment..."
        (cd "$SCRIPT_DIR" && uv venv)
    fi
    
    # Sync dependencies
    print_info "Syncing dependencies..."
    (cd "$SCRIPT_DIR" && uv sync)
    
    print_success "Environment ready"
}

# Setup environment
print_box "Delivery Test Case Converter"
echo ""
setup_environment
echo ""

# Run conversion
print_header "Converting spreadsheet to testcase JSON files"
print_info "Input: $INPUT_FILE"
print_info "Output: $OUTPUT_DIR"
if [[ -n "$SHEET_NAME" ]]; then
    print_info "Sheet: $SHEET_NAME"
fi
echo ""

# Build command - run from script directory but use absolute paths for input/output
ABS_INPUT_FILE=$(realpath "$INPUT_FILE")
ABS_OUTPUT_DIR=$(realpath -m "$OUTPUT_DIR")

CMD="cd \"$SCRIPT_DIR\" && uv run delivery \"$ABS_INPUT_FILE\" --output \"$ABS_OUTPUT_DIR\""
if [[ -n "$SHEET_NAME" ]]; then
    CMD="$CMD --sheet \"$SHEET_NAME\""
fi

# Run command
eval "$CMD"

echo ""
print_separator
print_box "Conversion Complete!"
echo ""
print_info "Output directory: $OUTPUT_DIR"

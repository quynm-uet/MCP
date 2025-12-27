#!/bin/bash

# STANDARD PREAMBLE: BEGIN (do not edit)

set -euo pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
source "${SCRIPT_DIR}/../common.sh"

# STANDARD PREAMBLE: END (do not edit)

usage() {
    echo "Usage: $0 <input_file> <output_file>"
    echo ""
    echo "Decode a base64-encoded file back to its original format."
    echo ""
    echo "Examples:"
    echo "  $0 document.b64 document.txt"
    echo "  $0 image.b64 image.png"
}

POSITIONAL_ARGS=()

while [[ $# -gt 0 ]]; do
  case $1 in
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
      POSITIONAL_ARGS+=("$1")
      ;;
  esac
  shift
done

ARGS_COUNT="${#POSITIONAL_ARGS[@]}"

if [[ "$ARGS_COUNT" -ne 2 ]]; then
    print_error "Invalid number of arguments: $ARGS_COUNT"
    usage
    exit 1
fi

set -- "${POSITIONAL_ARGS[@]}"

INPUT_FILE="$1"
OUTPUT_FILE="$2"

# Check if input file exists
check_file "$INPUT_FILE" "Input file"

# Run the Python script
print_info "Decoding file from base64..."
python3 "${SCRIPT_DIR}/decode_from_base64.py" "$INPUT_FILE" "$OUTPUT_FILE"

print_success "Done!"



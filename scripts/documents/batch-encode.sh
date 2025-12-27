#!/bin/bash

# STANDARD PREAMBLE: BEGIN (do not edit)

set -euo pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
source "${SCRIPT_DIR}/../common.sh"

# STANDARD PREAMBLE: END (do not edit)

usage() {
    echo "Usage: $0 <input_directory> <output_directory>"
    echo ""
    echo "Encode all files from input directory to base64 format in output directory."
    echo ""
    echo "Examples:"
    echo "  $0 md_replicas encoded"
    echo "  $0 /path/to/source /path/to/destination"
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

INPUT_DIR="$1"
OUTPUT_DIR="$2"

# Convert to absolute paths if relative
if [[ ! "$INPUT_DIR" = /* ]]; then
    INPUT_DIR="${SCRIPT_DIR}/${INPUT_DIR}"
fi

if [[ ! "$OUTPUT_DIR" = /* ]]; then
    OUTPUT_DIR="${SCRIPT_DIR}/${OUTPUT_DIR}"
fi

# Check if input directory exists
check_directory "$INPUT_DIR" "Input directory"

# Create output directory if it doesn't exist
if [[ ! -d "$OUTPUT_DIR" ]]; then
    print_info "Creating output directory: $OUTPUT_DIR"
    mkdir -p "$OUTPUT_DIR"
fi

print_header "Batch Encoding Files to Base64"
print_separator

# Count files
file_count=$(find "$INPUT_DIR" -type f | wc -l | tr -d ' ')
print_info "Found $file_count files to encode"
print_separator

# Process each file
processed=0
failed=0

while IFS= read -r -d '' file; do
    # Get relative path from input directory
    relative_path="${file#$INPUT_DIR/}"
    
    # Create output filename (keep original name, add .b64 extension)
    output_file="${OUTPUT_DIR}/${relative_path}.b64"
    
    # Create subdirectories if needed
    output_subdir=$(dirname "$output_file")
    if [[ ! -d "$output_subdir" ]]; then
        mkdir -p "$output_subdir"
    fi
    
    # Encode the file
    print_info "Encoding: $relative_path"
    
    if python3 "${SCRIPT_DIR}/encode_to_base64.py" "$file" "$output_file" > /dev/null 2>&1; then
        ((processed++))
    else
        print_error "Failed to encode: $relative_path"
        ((failed++))
    fi
done < <(find "$INPUT_DIR" -type f -print0)

print_separator
print_success "Encoding complete!"
print_info "Processed: $processed files"

if [[ $failed -gt 0 ]]; then
    print_warning "Failed: $failed files"
    exit 1
fi



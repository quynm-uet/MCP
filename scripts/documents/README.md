# Document Encoding/Decoding Scripts

This directory contains utility scripts for encoding and decoding files to/from base64 format.

## Quick Start (Bash Scripts)

### batch-encode.sh

Encodes all files from a directory to base64 format (batch processing).

**Usage:**
```bash
./batch-encode.sh <input_directory> <output_directory>
```

**Examples:**
```bash
./batch-encode.sh md_replicas encoded
./batch-encode.sh /path/to/source /path/to/destination
./batch-encode.sh --help
```

**What it does:**
- Processes all files in the input directory
- Creates base64-encoded versions with `.b64` extension
- Preserves directory structure
- Shows progress for each file

### encode-to-base64.sh

Encodes a single file to base64 format.

**Usage:**
```bash
./encode-to-base64.sh <input_file> <output_file>
```

**Examples:**
```bash
./encode-to-base64.sh document.txt document.b64
./encode-to-base64.sh image.png image.b64
./encode-to-base64.sh --help
```

### decode-from-base64.sh

Decodes a base64-encoded file back to its original format.

**Usage:**
```bash
./decode-from-base64.sh <input_file> <output_file>
```

**Examples:**
```bash
./decode-from-base64.sh document.b64 document.txt
./decode-from-base64.sh image.b64 image.png
./decode-from-base64.sh --help
```

## Python Scripts (Alternative)

You can also use the Python scripts directly:

### encode_to_base64.py

**Usage:**
```bash
python3 encode_to_base64.py <input_file> <output_file>
```

**Example:**
```bash
python3 encode_to_base64.py document.txt document.b64
```

**What it does:**
1. Reads the input file as binary
2. Encodes the binary content to base64
3. Writes the base64-encoded content to the output file

### decode_from_base64.py

**Usage:**
```bash
python3 decode_from_base64.py <input_file> <output_file>
```

**Example:**
```bash
python3 decode_from_base64.py document.b64 document.txt
```

**What it does:**
1. Reads the base64-encoded input file
2. Decodes the base64 content back to binary
3. Writes the decoded content to the output file

## Use Cases

- Encoding files for transmission or storage in text-based formats
- Embedding binary data in JSON or XML documents
- Creating base64 representations of documents for API calls
- Decoding base64-encoded data received from external systems

## Advanced Scripts

### generate-files-json.py

Generates SharePoint initial data files (`files.json`, `folders.json`, `sites.json`) from encoded documents.

**Usage:**
```bash
python3 generate-files-json.py
```

**What it does:**
- Reads all encoded files from `encoded/` directory
- Generates complete SharePoint data structure
- Creates 29 files across 5 sites with proper folder hierarchy
- Outputs to `mcp-tools-library/src/mcp_tools_library/internal_retail/sharepoint/initial_data/`

See [README-generate-files.md](README-generate-files.md) for detailed documentation.

### verify_file_contents.py

Verifies that all files stored in SharePoint's `file_contents.py` can be successfully decoded from base64 to readable text.

**Usage:**
```bash
python3 verify_file_contents.py
# or use the shell wrapper
./verify-file-contents.sh
```

**What it does:**
- Loads all files from `mcp_tools_library.internal_retail.sharepoint.file_contents`
- Attempts to decode each file from base64
- Verifies that decoded content is readable text
- Provides detailed statistics and reports

**Output includes:**
- Success/failure status for each file
- File sizes (encoded and decoded)
- Encoding type (UTF-8 or latin-1)
- Base64 overhead calculation (~33%)
- Preview of decoded content
- Detailed error messages for any failures

**Example output:**
```
SharePoint File Contents Verification
======================================================================

Verifying 29 files...

✓ 01FILE0C46847F90085E | Encoded: 17.6 KB  | Decoded: 13.2 KB 
✓ 01FILE132D422C422C4D | Encoded: 7.8 KB   | Decoded: 5.8 KB  
...

Summary:
  Total files:     29
  Successful:      29
  Failed:          0

Size Statistics (successful files):
  Total encoded:   794.9 KB
  Total decoded:   596.1 KB
  Compression:     25.0% (base64 overhead: ~33.3%)

All files verified successfully!
```

**Use cases:**
- Verify integrity of SharePoint file content after updates
- Check that all files can be decoded properly
- Get statistics about file sizes and encoding
- Troubleshoot file content issues

## Notes

- Both scripts work with any file type (text, binary, images, etc.)
- The scripts preserve the exact binary content during encoding/decoding
- Error handling is included for missing files and invalid base64 content


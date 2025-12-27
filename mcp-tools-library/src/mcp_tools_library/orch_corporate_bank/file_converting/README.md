# File Converting Tools

This toolset provides utilities for converting file content between text and base64 formats. These tools are specifically designed for working with SharePoint file content in the orch_corporate_bank domain.

## Overview

The file converting toolset includes two tools that handle base64 encoding and decoding operations:

1. **decode_base64_to_text** - Converts base64-encoded content to readable text
2. **encode_text_to_base64** - Converts text content to base64 format

These tools are essential for working with SharePoint files, as SharePoint stores file content in base64-encoded format.

## Tools

### decode_base64_to_text

Decodes base64-encoded content into readable text format.

**Use Case**: After retrieving file content from SharePoint using `sharepoint.get_file_content`, use this tool to convert the base64-encoded content into human-readable text.

**Input**:
- `encoded_content` (string, required): Base64-encoded file content

**Output**:
- `decoded_text` (string): Decoded text content
- `original_size_bytes` (integer): Size of the encoded content in bytes
- `decoded_size_bytes` (integer): Size of the decoded content in bytes

**Features**:
- Handles UTF-8 encoded text
- Falls back to latin-1 for non-UTF-8 content
- Provides size information for both encoded and decoded content
- Comprehensive error handling for invalid base64 content

**Example**:
```json
{
  "encoded_content": "SGVsbG8sIFdvcmxkIQ=="
}
```

Returns:
```json
{
  "decoded_text": "Hello, World!",
  "original_size_bytes": 20,
  "decoded_size_bytes": 13
}
```

### encode_text_to_base64

Encodes text content into base64 format.

**Use Case**: Before uploading or updating files in SharePoint using tools like `sharepoint.create_file` or `sharepoint.update_file`, use this tool to convert text content into the required base64 format.

**Input**:
- `text_content` (string, required): Plain text content to encode

**Output**:
- `encoded_content` (string): Base64-encoded content
- `original_size_bytes` (integer): Size of the original text in bytes
- `encoded_size_bytes` (integer): Size of the encoded content in bytes

**Features**:
- Encodes text using UTF-8
- Provides size information for both original and encoded content
- Handles Unicode characters correctly
- Preserves whitespace and special characters

**Example**:
```json
{
  "text_content": "Hello, World!"
}
```

Returns:
```json
{
  "encoded_content": "SGVsbG8sIFdvcmxkIQ==",
  "original_size_bytes": 13,
  "encoded_size_bytes": 20
}
```

## Typical Workflow

### Reading SharePoint Files

1. Use `sharepoint.get_file_content` to retrieve file content from SharePoint
2. Use `file_converting.decode_base64_to_text` to convert the base64 content to readable text
3. Process or display the text content

### Uploading to SharePoint

1. Prepare your text content
2. Use `file_converting.encode_text_to_base64` to convert text to base64 format
3. Use `sharepoint.create_file` or `sharepoint.update_file` with the encoded content

## Implementation Details

### Character Encoding

Both tools use UTF-8 encoding by default, which supports:
- ASCII characters
- Extended Latin characters
- Unicode characters (Chinese, Japanese, Korean, Arabic, Cyrillic, etc.)
- Emoji and special symbols

The decode tool includes a fallback to latin-1 encoding for binary content that cannot be decoded as UTF-8.

### Size Information

Both tools provide size information in their output:
- **original_size_bytes**: Size before conversion
- **decoded_size_bytes/encoded_size_bytes**: Size after conversion

Note: Base64 encoding typically increases size by approximately 33% due to the encoding overhead.

### Error Handling

Both tools include comprehensive error handling:
- Empty content validation
- Base64 decoding errors
- Character encoding errors
- Unexpected errors with descriptive messages

## Testing

The toolset includes comprehensive test coverage:
- Simple text encoding/decoding
- Multiline text
- Special characters
- Unicode characters (multiple languages)
- Large text content (10KB+)
- JSON content
- Markdown content
- Whitespace preservation
- Round-trip conversion
- Error scenarios
- Size calculation verification

Run tests:
```bash
cd mcp-tools-library
uv run pytest tests/orch_corporate_bank/file_converting/ -v
```

## Integration with SharePoint Tools

These tools are designed to work seamlessly with SharePoint tools in the orch_corporate_bank domain:

```
SharePoint File Operations Flow:
┌────────────────────────────────────────────────────────────┐
│                                                            │
│  Reading Files:                                            │
│  sharepoint.get_file_content → file_converting.decode     │
│                                                            │
│  Writing Files:                                            │
│  file_converting.encode → sharepoint.create_file          │
│  file_converting.encode → sharepoint.update_file          │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

## References

- Original implementation: `mcp-tools-library/src/mcp_tools_library/internal_retail/file_converting`
- Conversion scripts: `scripts/documents/encode_to_base64.py` and `scripts/documents/decode_from_base64.py`
- SharePoint models: `mcp-tools-library/src/mcp_tools_library/sharepoint/models.py`
# Content Separation Pattern

## Overview

To keep `files.json` readable and manageable, we've separated the actual file contents (base64-encoded) into a separate Python dictionary file.

## Structure

### files.json
Contains file metadata with content identifiers:
```json
{
  "Id": "01FILE123...",
  "Name": "document.docx",
  "Content": "__CONTENT__01FILE123...__",
  ...
}
```

### file_contents.py
Contains the actual base64 content mapped by file ID:
```python
FILE_CONTENTS = {
    "01FILE123...": "base64_encoded_content_here...",
    ...
}

def get_file_content(file_id: str) -> str:
    return FILE_CONTENTS.get(file_id, "")
```

## Benefits

1. **Readability**: `files.json` remains small and readable (17KB vs 796KB)
2. **Maintainability**: Easier to update metadata without dealing with huge base64 strings
3. **Version Control**: Git diffs are more meaningful for metadata changes
4. **Performance**: Python can load the content dictionary efficiently

## Usage in Tools

Tools that need file content use the helper function:

```python
from ..file_contents import get_file_content as get_file_content_from_dict

# In tool implementation
content_identifier = file.get("Content", "")
if content_identifier.startswith("__CONTENT__"):
    file_id = content_identifier.replace("__CONTENT__", "").replace("__", "")
    content = get_file_content_from_dict(file_id)
```

## Regenerating Content

To regenerate the separation after updating files.json:

```bash
python3 scripts/documents/extract-content-to-dict.py
```

This script:
1. Reads `files.json`
2. Extracts all `Content` fields
3. Creates `file_contents.py` with the content dictionary
4. Updates `files.json` with content identifiers

## File Locations

- **files.json**: `mcp-tools-library/src/mcp_tools_library/internal_retail/sharepoint/initial_data/files.json`
- **file_contents.py**: `mcp-tools-library/src/mcp_tools_library/internal_retail/sharepoint/file_contents.py`
- **Extract script**: `scripts/documents/extract-content-to-dict.py`



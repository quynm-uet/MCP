#!/usr/bin/env python3
"""
Extract file contents from files.json to a separate Python dictionary

This script reads files.json, extracts the Content field from each file,
stores it in a Python dictionary file, and replaces the Content field
with a content identifier.
"""

import json
import sys
from pathlib import Path


def extract_content(files_json_path: Path, output_py_path: Path):
    """Extract content from files.json to a Python dict file."""
    
    # Read files.json
    print(f"Reading: {files_json_path}")
    with open(files_json_path, 'r', encoding='utf-8') as f:
        files = json.load(f)
    
    # Extract content to dictionary
    content_dict = {}
    updated_files = []
    
    for file_obj in files:
        file_id = file_obj['Id']
        content = file_obj.get('Content', '')
        
        if content:
            # Store content in dictionary
            content_dict[file_id] = content
            
            # Replace Content with identifier
            file_obj_copy = file_obj.copy()
            file_obj_copy['Content'] = f"__CONTENT__{file_id}__"
            updated_files.append(file_obj_copy)
        else:
            updated_files.append(file_obj)
    
    print(f"Extracted content for {len(content_dict)} files")
    
    # Write updated files.json
    print(f"Writing updated files.json: {files_json_path}")
    with open(files_json_path, 'w', encoding='utf-8') as f:
        json.dump(updated_files, f, indent=2, ensure_ascii=False)
    
    # Write content dictionary as Python file
    print(f"Writing content dictionary: {output_py_path}")
    with open(output_py_path, 'w', encoding='utf-8') as f:
        f.write('"""File contents stored as base64 strings."""\n\n')
        f.write('# This file contains the actual base64-encoded content of SharePoint files.\n')
        f.write('# The content is stored separately to keep files.json readable.\n\n')
        f.write('FILE_CONTENTS = {\n')
        
        for file_id, content in sorted(content_dict.items()):
            # Write each entry on a single line for compactness
            f.write(f'    "{file_id}": "{content}",\n')
        
        f.write('}\n\n\n')
        f.write('def get_file_content(file_id: str) -> str:\n')
        f.write('    """Get base64 content for a file by ID."""\n')
        f.write('    return FILE_CONTENTS.get(file_id, "")\n')
    
    print(f"\n✅ Successfully extracted {len(content_dict)} file contents")
    print(f"   - Updated: {files_json_path}")
    print(f"   - Created: {output_py_path}")


def main():
    # Paths
    files_json_path = Path("/Users/liinda/work/project-m-copilot-mock-tools/mcp-tools-library/src/mcp_tools_library/internal_retail/sharepoint/initial_data/files.json")
    output_py_path = Path("/Users/liinda/work/project-m-copilot-mock-tools/mcp-tools-library/src/mcp_tools_library/internal_retail/sharepoint/file_contents.py")
    
    if not files_json_path.exists():
        print(f"Error: {files_json_path} not found")
        sys.exit(1)
    
    extract_content(files_json_path, output_py_path)


if __name__ == "__main__":
    main()



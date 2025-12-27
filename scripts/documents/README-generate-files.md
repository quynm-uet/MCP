# Generate SharePoint Files JSON

This script generates the `files.json`, `folders.json`, and `sites.json` for the internal_retail SharePoint toolset based on the folder structure and encoded document files.

## Usage

```bash
python3 generate-files-json.py
```

## What it does

1. Reads all base64-encoded files from the `encoded/` directory
2. Generates file entries with proper metadata (ID, path, size, media type, etc.)
3. Creates folder structure entries matching the SharePoint hierarchy
4. Creates site entries for each SharePoint library
5. Writes three JSON files to `mcp-tools-library/src/mcp_tools_library/internal_retail/sharepoint/initial_data/`:
   - `files.json` - All document files with base64 content
   - `folders.json` - Folder structure
   - `sites.json` - SharePoint sites

## Folder Structure

The script uses a predefined folder structure mapping:

- **SharePoint HR Policy Library** (site_hr_policy)
  - Letters/Employment Verification/2025/ - 2 files
  - Root - 13 files
  
- **SharePoint Finance Policy Library** (site_finance_policy)
  - Root - 7 files
  - Audit/ - 1 file
  
- **SharePoint IT Knowledge Library** (site_it_knowledge)
  - Root - 1 file
  
- **SharePoint Technology Policy Library** (site_tech_policy)
  - Root - 3 files
  - IT Hardware Lifecycle/ - 1 file
  
- **SharePoint Technology Catalog Library** (site_tech_catalog)
  - Root - 1 file

## Generated Statistics

- **Total files**: 29
- **Total folders**: 10 (including root folders)
- **Total sites**: 5

## Features

- Deterministic ID generation (MD5-based)
- Proper media type detection based on file extension
- Realistic last modified dates (varied by file)
- Proper folder hierarchy with parent_id references
- Base64 content embedded in file entries
- Proper ETag generation for each item

## Requirements

- Encoded files must exist in `scripts/documents/encoded/` directory
- Each file should have `.md.b64` extension
- Python 3.6+ required

## Notes

- The script automatically calculates file sizes from base64 content
- Last modified dates are varied to make data more realistic
- All IDs are deterministically generated for consistency



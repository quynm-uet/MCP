#!/usr/bin/env python3
"""
Generate files.json for SharePoint initial data

Reads the folder structure and encoded files to generate a complete files.json
for the internal_retail SharePoint toolset.
"""

import json
import os
import sys
from pathlib import Path
from datetime import datetime, timedelta
import hashlib

# Folder structure mapping
FOLDER_STRUCTURE = {
    "SharePoint HR Policy Library": {
        "site_id": "site_hr_policy",
        "site_url": "https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        "site_title": "SharePoint HR Policy Library",
        "folders": {
            "Letters": {
                "Employment Verification": {
                    "2025": [
                        "EV‑INC‑2025.docx",
                        "EV‑EMP‑2025.docx"
                    ]
                }
            },
            "root": [
                "Employment Verification Policy 2025.pptx",
                "Payroll & State Tax FAQ 2025.aspx",
                "DC Timekeeping SOP — NV_OH Sites 2025.docx",
                "DC Overtime & Meal Policy 2025.pdf",
                "Approval Matrix 2025.xlsx",
                "Company Blackout Calendar 2025.xlsx",
                "PTO Policy & CX Addendum 2025.docx",
                "PTO Policy 2025.pdf",
                "Benefits QLE Guide 2025.docx",
                "Withholding Updates Tracker.xlsx",
                "Company Holiday Calendar 2025.xlsx",
                "CX Coverage Guidelines 2025.pptx",
                "Volunteer Time Off (VTO) Policy 2025.md"
            ]
        }
    },
    "SharePoint Finance Policy Library": {
        "site_id": "site_finance_policy",
        "site_url": "https://hearthlinegoods.sharepoint.com/sites/finance-policy-library",
        "site_title": "SharePoint Finance Policy Library",
        "folders": {
            "root": [
                "Travel Pre‑Approval Matrix 2025.xlsx",
                "International Travel Compliance 2025.html",
                "Per Diem Rates 2025.csv",
                "Corporate Card Program Guide 2025.html",
                "Reconciliation Audit Process 2025.pdf",
                "T&E Policy 2025.html",
                "Travel Policy Addendum — Mixed Itineraries 2025.docx"
            ],
            "Audit": [
                "Reconciliation_Audit.xlsx"
            ]
        }
    },
    "SharePoint IT Knowledge Library": {
        "site_id": "site_it_knowledge",
        "site_url": "https://hearthlinegoods.sharepoint.com/sites/it-knowledge-library",
        "site_title": "SharePoint IT Knowledge Library",
        "folders": {
            "root": [
                "VPN & MFA Setup Guide_2025.pptx"
            ]
        }
    },
    "SharePoint Technology Policy Library": {
        "site_id": "site_tech_policy",
        "site_url": "https://hearthlinegoods.sharepoint.com/sites/technology-policy-library",
        "site_title": "SharePoint Technology Policy Library",
        "folders": {
            "root": [
                "IT Hardware Lifecycle 2025.pptx",
                "Technology Coverage Guidelines 2025.pptx",
                "Quarterly Approved Software List Q2‑2025.html"
            ],
            "IT Hardware Lifecycle": [
                "Checklist — 2025.pdf"
            ]
        }
    },
    "SharePoint Technology Catalog Library": {
        "site_id": "site_tech_catalog",
        "site_url": "https://hearthlinegoods.sharepoint.com/sites/technology-catalog-library",
        "site_title": "SharePoint Technology Catalog Library",
        "folders": {
            "root": [
                "Software Entitlements Catalog 2025.xlsx"
            ]
        }
    }
}

# Media type mapping by file extension
MEDIA_TYPES = {
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".pdf": "application/pdf",
    ".html": "text/html",
    ".aspx": "text/html",
    ".csv": "text/csv",
    ".md": "text/markdown"
}


def get_media_type(filename: str) -> str:
    """Get media type based on file extension."""
    ext = Path(filename).suffix.lower()
    return MEDIA_TYPES.get(ext, "application/octet-stream")


def generate_file_id(site_id: str, path: str) -> str:
    """Generate a deterministic file ID."""
    hash_input = f"{site_id}:{path}"
    hash_hex = hashlib.md5(hash_input.encode()).hexdigest()[:16].upper()
    return f"01FILE{hash_hex}"


def generate_folder_id(site_id: str, path: str) -> str:
    """Generate a deterministic folder ID."""
    hash_input = f"{site_id}:{path}"
    hash_hex = hashlib.md5(hash_input.encode()).hexdigest()[:16].upper()
    return f"01FOLDER{hash_hex}"


def generate_etag() -> str:
    """Generate a random-looking ETag."""
    import uuid
    return f"{{{str(uuid.uuid4()).upper()}}},1"


def read_encoded_file(encoded_dir: Path, filename: str) -> str:
    """Read base64 content from encoded file."""
    # The encoded files have .md.b64 extension
    encoded_file = encoded_dir / f"{filename}.md.b64"
    
    if not encoded_file.exists():
        print(f"Warning: Encoded file not found: {encoded_file}")
        return ""
    
    with open(encoded_file, 'r', encoding='utf-8') as f:
        return f.read().strip()


def build_folder_path(site_title: str, folder_path: list) -> str:
    """Build full folder path."""
    if not folder_path:
        return site_title
    return f"{site_title}/{'/'.join(folder_path)}"


def process_folder_structure(site_title: str, site_id: str, folders: dict, encoded_dir: Path, 
                            base_date: datetime, file_counter: dict) -> tuple:
    """Process folder structure recursively and generate files and folders."""
    files = []
    folder_items = []
    
    def process_level(current_folders, folder_path=[]):
        nonlocal file_counter
        
        for key, value in current_folders.items():
            if key == "root":
                # Process files in root
                for filename in value:
                    file_counter['count'] += 1
                    item_id = file_counter['count']
                    
                    full_path = f"{build_folder_path(site_title, folder_path)}/{filename}"
                    file_id = generate_file_id(site_id, full_path)
                    
                    # Determine folder_id
                    if folder_path:
                        folder_full_path = build_folder_path(site_title, folder_path)
                        folder_id = generate_folder_id(site_id, folder_full_path)
                    else:
                        folder_id = generate_folder_id(site_id, site_title)
                    
                    # Read encoded content
                    content = read_encoded_file(encoded_dir, filename)
                    
                    # Get file size (approximate from base64)
                    size = len(content) * 3 // 4 if content else 1024
                    
                    # Generate last modified date (vary by file)
                    days_offset = (item_id * 7) % 90
                    last_modified = (base_date - timedelta(days=days_offset)).isoformat() + "Z"
                    
                    file_obj = {
                        "Id": file_id,
                        "Name": filename,
                        "DisplayName": Path(filename).stem,
                        "Path": full_path,
                        "LastModified": last_modified,
                        "Size": size,
                        "MediaType": get_media_type(filename),
                        "IsFolder": False,
                        "ETag": generate_etag(),
                        "FileLocator": None,
                        "site_id": site_id,
                        "folder_id": folder_id,
                        "ItemId": item_id,
                        "Content": content
                    }
                    
                    files.append(file_obj)
                    
            elif isinstance(value, list):
                # This is a folder with files
                folder_full_path = build_folder_path(site_title, folder_path + [key])
                folder_id = generate_folder_id(site_id, folder_full_path)
                
                # Create folder entry
                parent_id = None
                if folder_path:
                    parent_full_path = build_folder_path(site_title, folder_path)
                    parent_id = generate_folder_id(site_id, parent_full_path)
                else:
                    # Parent is the root folder of the site
                    parent_id = generate_folder_id(site_id, site_title)
                
                folder_obj = {
                    "Id": folder_id,
                    "Name": key,
                    "DisplayName": key,
                    "Path": folder_full_path,
                    "LastModified": base_date.isoformat() + "Z",
                    "Size": 0,
                    "MediaType": "application/vnd.ms-folder",
                    "IsFolder": True,
                    "ETag": generate_etag(),
                    "FileLocator": None,
                    "site_id": site_id,
                    "parent_id": parent_id
                }
                
                folder_items.append(folder_obj)
                
                # Process files in this folder
                for filename in value:
                    file_counter['count'] += 1
                    item_id = file_counter['count']
                    
                    full_path = f"{folder_full_path}/{filename}"
                    file_id = generate_file_id(site_id, full_path)
                    
                    content = read_encoded_file(encoded_dir, filename)
                    size = len(content) * 3 // 4 if content else 1024
                    
                    days_offset = (item_id * 7) % 90
                    last_modified = (base_date - timedelta(days=days_offset)).isoformat() + "Z"
                    
                    file_obj = {
                        "Id": file_id,
                        "Name": filename,
                        "DisplayName": Path(filename).stem,
                        "Path": full_path,
                        "LastModified": last_modified,
                        "Size": size,
                        "MediaType": get_media_type(filename),
                        "IsFolder": False,
                        "ETag": generate_etag(),
                        "FileLocator": None,
                        "site_id": site_id,
                        "folder_id": folder_id,
                        "ItemId": item_id,
                        "Content": content
                    }
                    
                    files.append(file_obj)
                    
            elif isinstance(value, dict):
                # This is a nested folder structure
                folder_full_path = build_folder_path(site_title, folder_path + [key])
                folder_id = generate_folder_id(site_id, folder_full_path)
                
                # Create folder entry
                parent_id = None
                if folder_path:
                    parent_full_path = build_folder_path(site_title, folder_path)
                    parent_id = generate_folder_id(site_id, parent_full_path)
                else:
                    parent_id = generate_folder_id(site_id, site_title)
                
                folder_obj = {
                    "Id": folder_id,
                    "Name": key,
                    "DisplayName": key,
                    "Path": folder_full_path,
                    "LastModified": base_date.isoformat() + "Z",
                    "Size": 0,
                    "MediaType": "application/vnd.ms-folder",
                    "IsFolder": True,
                    "ETag": generate_etag(),
                    "FileLocator": None,
                    "site_id": site_id,
                    "parent_id": parent_id
                }
                
                folder_items.append(folder_obj)
                
                # Recurse into nested structure
                process_level(value, folder_path + [key])
    
    # Create root folder for the site
    root_folder_id = generate_folder_id(site_id, site_title)
    root_folder = {
        "Id": root_folder_id,
        "Name": site_title,
        "DisplayName": site_title,
        "Path": site_title,
        "LastModified": base_date.isoformat() + "Z",
        "Size": 0,
        "MediaType": "application/vnd.ms-folder",
        "IsFolder": True,
        "ETag": generate_etag(),
        "FileLocator": None,
        "site_id": site_id,
        "parent_id": None
    }
    folder_items.insert(0, root_folder)
    
    process_level(folders)
    
    return files, folder_items


def main():
    script_dir = Path(__file__).parent
    encoded_dir = script_dir / "encoded"
    output_file = Path("/Users/liinda/work/project-m-copilot-mock-tools/mcp-tools-library/src/mcp_tools_library/internal_retail/sharepoint/initial_data/files.json")
    
    if not encoded_dir.exists():
        print(f"Error: Encoded directory not found: {encoded_dir}")
        sys.exit(1)
    
    print(f"Reading encoded files from: {encoded_dir}")
    print(f"Output file: {output_file}")
    print()
    
    all_files = []
    all_folders = []
    file_counter = {'count': 0}
    base_date = datetime(2025, 1, 15, 10, 0, 0)
    
    # Process each site
    for site_title, site_config in FOLDER_STRUCTURE.items():
        print(f"Processing site: {site_title}")
        site_id = site_config["site_id"]
        folders = site_config["folders"]
        
        files, folder_items = process_folder_structure(
            site_title, site_id, folders, encoded_dir, base_date, file_counter
        )
        
        all_files.extend(files)
        all_folders.extend(folder_items)
        
        print(f"  - Generated {len(files)} files")
        print(f"  - Generated {len(folder_items)} folders")
    
    print()
    print(f"Total files: {len(all_files)}")
    print(f"Total folders: {len(all_folders)}")
    
    # Write files.json
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_files, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Successfully wrote {output_file}")
    
    # Also generate folders.json and sites.json
    folders_file = output_file.parent / "folders.json"
    with open(folders_file, 'w', encoding='utf-8') as f:
        json.dump(all_folders, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Successfully wrote {folders_file}")
    
    # Generate sites.json
    sites = []
    for site_title, site_config in FOLDER_STRUCTURE.items():
        site_obj = {
            "id": site_config["site_id"],
            "url": site_config["site_url"],
            "title": site_config["site_title"],
            "description": f"Site for {site_title}"
        }
        sites.append(site_obj)
    
    sites_file = output_file.parent / "sites.json"
    with open(sites_file, 'w', encoding='utf-8') as f:
        json.dump(sites, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Successfully wrote {sites_file}")


if __name__ == "__main__":
    main()


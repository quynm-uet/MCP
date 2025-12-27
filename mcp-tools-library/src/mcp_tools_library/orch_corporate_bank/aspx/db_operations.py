"""Database operations for ASPX pages."""

from typing import Optional

from mcp_core import InMemoryDatabase

from mcp_tools_library.orch_corporate_bank.sharepoint.models import File

from .utils import decode_base64_content, encode_base64_content, merge_content


def get_aspx_page_by_path(db: InMemoryDatabase, file_path: str) -> Optional[File]:
    """
    Get an ASPX page file by its path.
    
    Args:
        db: The in-memory database instance
        file_path: Path to the ASPX page (e.g., '/Risk and Compliance/Regulatory Updates.aspx')
        
    Returns:
        File object if found, None otherwise
    """
    files = db.get_all(File)
    
    # Normalize path for comparison (remove leading slash if present)
    normalized_path = file_path.lstrip('/')
    
    for file in files:
        # Check if it's an ASPX file and path matches
        if file.Path == normalized_path and file.Name.endswith('.aspx'):
            return file
    
    return None


def update_aspx_page_content(
    db: InMemoryDatabase,
    file_path: str,
    new_content: str,
    position: str = "bottom"
) -> File:
    """
    Update the content of an ASPX page.
    
    Args:
        db: The in-memory database instance
        file_path: Path to the ASPX page
        new_content: The new content to add
        position: Where to add content ('top', 'bottom', or 'replace')
        
    Returns:
        Updated File object
        
    Raises:
        ValueError: If the file is not found or position is invalid
    """
    # Get the existing file
    aspx_file = get_aspx_page_by_path(db, file_path)
    if not aspx_file:
        raise ValueError(f"ASPX page not found at path: {file_path}")
    
    # Decode existing content
    existing_text = ""
    if aspx_file.Content:
        try:
            existing_text = decode_base64_content(aspx_file.Content)
        except ValueError:
            # If content is not base64, treat as plain text
            existing_text = aspx_file.Content
    
    # Merge content based on position
    merged_text = merge_content(existing_text, new_content, position)  # type: ignore
    
    # Encode back to base64
    encoded_content = encode_base64_content(merged_text)
    
    # Update file content
    file_dict = aspx_file.model_dump()
    file_dict["Content"] = encoded_content
    
    # Update in database
    updated_file = File(**file_dict)
    return db.update(updated_file)

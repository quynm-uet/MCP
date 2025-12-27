import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)

# Constants for ID prefixes
FOLDER_PREFIX = "01FOLDER"
FILE_PREFIX = "01FILE"
LINK_PREFIX = "LINK"
ETAG_PREFIX = "ETAG"

# Fixed timestamp for repeatability in testing
FIXED_TIMESTAMP = "2025-12-21T10:00:00"


def get_fixed_timestamp() -> str:
    """
    Returns a fixed timestamp for repeatability.
    
    According to MCP development rules, using fixed timestamps improves
    test repeatability and determinism, which is preferred over dynamic timestamps
    for fields tracking creation or update times.
    
    Returns:
        str: Fixed ISO format timestamp
    """
    return FIXED_TIMESTAMP


def generate_id(
    prefix: str,
    existing_items: Optional[Dict[str, str]] = None,
) -> str:
    """
    Generate a unique ID with the given prefix.

    Iterates from 0 until finding an ID that doesn't exist in existing_items.

    Args:
        prefix: The prefix to use for the ID.
        existing_items: Dictionary of existing items to check for ID collisions.

    Returns:
        A unique ID.
    """
    count = 0

    while True:
        new_id = f"{prefix}{count:08d}"

        # If no existing items to check against, or the ID doesn't exist, return it
        if existing_items is None or new_id not in existing_items:
            return new_id

        # Otherwise, increment the counter and try again
        count += 1


def generate_folder_id(existing_folders: Optional[Dict[str, str]] = None) -> str:
    """Generate a unique folder ID."""
    return generate_id(FOLDER_PREFIX, existing_folders)


def generate_file_id(existing_files: Optional[Dict[str, str]] = None) -> str:
    """Generate a unique file ID."""
    return generate_id(FILE_PREFIX, existing_files)


def generate_link_id(existing_links: Optional[Dict[str, str]] = None) -> str:
    """Generate a unique link ID."""
    return generate_id(LINK_PREFIX, existing_links)


def generate_etag(existing_etags: Optional[Dict[str, str]] = None) -> str:
    """Generate a unique ETag with proper formatting."""
    etag = generate_id(ETAG_PREFIX, existing_etags)
    return f"{{{etag}}},1"
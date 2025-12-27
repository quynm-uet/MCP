"""Utility functions for ASPX content manipulation."""

import base64
from typing import Literal


def decode_base64_content(base64_content: str) -> str:
    """
    Decode base64-encoded content to plain text.
    
    Args:
        base64_content: Base64-encoded string
        
    Returns:
        Decoded text string
    """
    try:
        decoded_bytes = base64.b64decode(base64_content)
        return decoded_bytes.decode('utf-8')
    except Exception as e:
        raise ValueError(f"Failed to decode base64 content: {str(e)}")


def encode_base64_content(text_content: str) -> str:
    """
    Encode plain text content to base64.
    
    Args:
        text_content: Plain text string
        
    Returns:
        Base64-encoded string
    """
    try:
        encoded_bytes = text_content.encode('utf-8')
        return base64.b64encode(encoded_bytes).decode('utf-8')
    except Exception as e:
        raise ValueError(f"Failed to encode content to base64: {str(e)}")


def merge_content(
    existing_content: str,
    new_content: str,
    position: Literal["top", "bottom", "replace"] = "bottom"
) -> str:
    """
    Merge new content with existing content based on position.
    
    Args:
        existing_content: The current content of the page
        new_content: The new content to add
        position: Where to add the content:
            - 'top': Prepend new content at the beginning
            - 'bottom': Append new content at the end
            - 'replace': Replace entire content with new content
            
    Returns:
        The merged content string
    """
    if position == "replace":
        return new_content
    elif position == "top":
        return new_content + existing_content
    elif position == "bottom":
        return existing_content + new_content
    else:
        raise ValueError(f"Invalid position: {position}. Must be 'top', 'bottom', or 'replace'")

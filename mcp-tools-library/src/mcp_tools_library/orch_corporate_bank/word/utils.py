"""Utility functions for Word document manipulation."""

import re
from typing import Dict, Optional, Tuple


def replace_placeholders(content: str, fields: Dict[str, str]) -> str:
    """
    Replace all {{field_name}} placeholders in content with provided values.
    
    Args:
        content: Document content with placeholders like {{Legal Name}}
        fields: Dictionary mapping field names to their values
        
    Returns:
        Content with placeholders replaced by values
        
    Examples:
        >>> content = "Client: {{Legal Name}}\\nDate: {{Date}}"
        >>> fields = {"Legal Name": "TechCorp", "Date": "2025-12-07"}
        >>> replace_placeholders(content, fields)
        'Client: TechCorp\\nDate: 2025-12-07'
    """
    result = content
    
    # Replace each field placeholder with its value
    for field_name, field_value in fields.items():
        # Use regex to find {{field_name}} patterns (case-sensitive)
        pattern = r'\{\{' + re.escape(field_name) + r'\}\}'
        result = re.sub(pattern, field_value, result)
    
    return result


def find_section(content: str, section_name: str) -> Tuple[int, int]:
    """
    Find the start and end positions of a named section in the document content.
    
    Sections are marked by headers like:
    # Section Name
    or
    ## Section Name
    
    The section ends at the next section header of the same or higher level,
    or at the end of the document.
    
    Args:
        content: Document content with section markers
        section_name: Name of the section to find
        
    Returns:
        Tuple of (start_pos, end_pos) for the section content.
        Returns (-1, -1) if section not found.
        
    Examples:
        >>> content = "# Credit Memo\\nContent here\\n# Other Section"
        >>> find_section(content, "Credit Memo")
        (0, 28)
    """
    # Pattern to find section headers (# or ## Section Name)
    # Group 1: section level (# or ##)
    # Group 2: section name
    section_pattern = r'^(#{1,6})\s+(.+?)$'
    
    lines = content.split('\n')
    start_line = -1
    section_level = 0
    
    # Find the start of the target section
    for i, line in enumerate(lines):
        match = re.match(section_pattern, line.strip())
        if match:
            level = len(match.group(1))  # Count # symbols
            name = match.group(2).strip()
            
            if name == section_name:
                start_line = i
                section_level = level
                break
    
    if start_line == -1:
        # Section not found
        return (-1, -1)
    
    # Find the end of the section (next header of same or higher level)
    end_line = len(lines)  # Default to end of document
    
    for i in range(start_line + 1, len(lines)):
        match = re.match(section_pattern, lines[i].strip())
        if match:
            level = len(match.group(1))
            if level <= section_level:
                # Found next section of same or higher level
                end_line = i
                break
    
    # Convert line numbers to character positions
    start_pos = sum(len(lines[i]) + 1 for i in range(start_line))  # +1 for \n
    end_pos = sum(len(lines[i]) + 1 for i in range(end_line))
    
    # Adjust end_pos to not include the trailing newline
    if end_pos > 0 and content[end_pos - 1:end_pos] == '\n':
        end_pos -= 1
    
    return (start_pos, end_pos)


def validate_file_path(path: str) -> None:
    """
    Validate that a file path is safe and well-formed.
    
    Args:
        path: File path to validate
        
    Raises:
        ValueError: If the path is invalid or potentially unsafe
        
    Examples:
        >>> validate_file_path("Templates/Form.docx")  # OK
        >>> validate_file_path("../../../etc/passwd")  # Raises ValueError
    """
    if not path:
        raise ValueError("File path cannot be empty")
    
    # Check for directory traversal attempts
    if '..' in path:
        raise ValueError(f"File path cannot contain '..': {path}")
    
    # Check for absolute paths (should be relative)
    if path.startswith('/') or (len(path) > 1 and path[1] == ':'):
        raise ValueError(f"File path must be relative, not absolute: {path}")
    
    # Check for invalid characters that could cause issues
    invalid_chars = ['<', '>', ':', '"', '|', '?', '*']
    for char in invalid_chars:
        if char in path:
            raise ValueError(f"File path contains invalid character '{char}': {path}")
    
    # Check that path ends with .docx (Word document)
    if not path.lower().endswith('.docx'):
        raise ValueError(f"File path must end with '.docx': {path}")


def extract_placeholder_names(content: str) -> list[str]:
    """
    Extract all unique placeholder names from content.
    
    Args:
        content: Document content with {{field_name}} placeholders
        
    Returns:
        List of unique placeholder names found in the content
        
    Examples:
        >>> content = "Name: {{Legal Name}}\\nDate: {{Date}}\\nName: {{Legal Name}}"
        >>> extract_placeholder_names(content)
        ['Legal Name', 'Date']
    """
    # Find all {{placeholder}} patterns
    pattern = r'\{\{([^}]+)\}\}'
    matches = re.findall(pattern, content)
    
    # Return unique placeholder names, preserving order
    seen = set()
    unique_names = []
    for name in matches:
        name = name.strip()
        if name not in seen:
            seen.add(name)
            unique_names.append(name)
    
    return unique_names
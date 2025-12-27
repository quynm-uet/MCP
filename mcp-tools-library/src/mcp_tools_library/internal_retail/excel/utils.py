"""Utility functions for datetime handling in Excel Online tools."""

import datetime
import re
from typing import Any


def format_datetime(value: Any, format_string: str) -> str:
    """
    Format a datetime string or datetime object according to the specified format.

    Args:
        value: The datetime value to format. Can be a string or datetime object.
        format_string: The format string to use for formatting.

    Returns:
        Formatted datetime string.

    Examples:
        >>> format_datetime("2023-01-15T10:30:00Z", "MM/DD/YYYY")
        "01/15/2023"

        >>> format_datetime("2023-01-15T10:30:00Z", "YYYY-MM-DD HH:mm")
        "2023-01-15 10:30"
    """
    # If value is not a string, return it as is
    if not isinstance(value, str):
        return str(value)

    # Check if value looks like an ISO datetime
    iso_pattern = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}")
    if not iso_pattern.search(value):
        return value

    try:
        # Parse the ISO datetime string
        dt = datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))

        # Convert Excel-style format to Python's datetime format
        python_format = format_string
        python_format = python_format.replace("YYYY", "%Y")
        python_format = python_format.replace("MM", "%m")
        python_format = python_format.replace("DD", "%d")
        python_format = python_format.replace("HH", "%H")
        python_format = python_format.replace("mm", "%M")
        python_format = python_format.replace("ss", "%S")

        # Format the datetime according to the specified format
        return dt.strftime(python_format)
    except (ValueError, TypeError):
        # If parsing fails, return the original value
        return value


def is_datetime_field(field_name: str) -> bool:
    """
    Determine if a field is likely to contain datetime values based on its name.

    Args:
        field_name: The name of the field to check.

    Returns:
        True if the field name suggests it contains datetime values, False otherwise.
    """
    datetime_indicators = ["date", "time", "created", "modified", "timestamp", "scheduled", "due"]
    return any(indicator in field_name.lower() for indicator in datetime_indicators)


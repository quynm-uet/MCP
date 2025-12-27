#!/usr/bin/env python3
"""
Utility helper functions for the retail MCP server.
Contains common functions for timestamp handling, string matching, and data loading.
"""

from typing import Dict, Any, Optional, List
import logging
import json
import os
import re
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database path
DB_PATH = "db"

def replace_current_timestamp_placeholders(response: Any) -> Any:
    """
    Recursively replace timestamp placeholders with actual timestamps.
    Supports:
    - 'CURRENT_TIMESTAMP' -> current time
    - 'CURRENT_TIMESTAMP_PLUS_1_DAY' -> current time + 1 day  
    - 'CURRENT_TIMESTAMP_PLUS_2_DAYS' -> current time + 2 days
    - 'CURRENT_TIMESTAMP_MINUS_2_DAYS' -> current time - 2 days
    - 'CURRENT_TIMESTAMP_MINUS_1_WEEK' -> current time - 1 week
    - etc.
    """
    if isinstance(response, dict):
        result = {}
        for key, value in response.items():
            result[key] = replace_current_timestamp_placeholders(value)
        return result
    elif isinstance(response, list):
        return [replace_current_timestamp_placeholders(item) for item in response]
    elif isinstance(response, str):
        if response == "CURRENT_TIMESTAMP":
            # Generate current timestamp with milliseconds
            now = datetime.utcnow()
            return now.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
        elif response.startswith("CURRENT_TIMESTAMP_PLUS_") or response.startswith("CURRENT_TIMESTAMP_MINUS_"):
            # Handle offset timestamps like "CURRENT_TIMESTAMP_PLUS_2_DAYS" or "CURRENT_TIMESTAMP_MINUS_2_DAYS"
            
            try:
                # Determine if it's addition or subtraction
                is_plus = response.startswith("CURRENT_TIMESTAMP_PLUS_")
                
                # Extract the offset part
                if is_plus:
                    offset_part = response.replace("CURRENT_TIMESTAMP_PLUS_", "")
                else:
                    offset_part = response.replace("CURRENT_TIMESTAMP_MINUS_", "")
                
                now = datetime.utcnow()
                
                if "DAY" in offset_part:
                    # Extract number of days - handle patterns like "2_DAYS", "1_DAY"
                    match = re.search(r'(\d+)_DAYS?', offset_part)
                    if match:
                        days = int(match.group(1))
                        delta = timedelta(days=days)
                    else:
                        delta = timedelta(days=2)  # Default 2 days
                elif "HOUR" in offset_part:
                    # Extract number of hours - handle patterns like "3_HOURS", "1_HOUR"
                    match = re.search(r'(\d+)_HOURS?', offset_part)
                    if match:
                        hours = int(match.group(1))
                        delta = timedelta(hours=hours)
                    else:
                        delta = timedelta(hours=2)  # Default 2 hours
                elif "WEEK" in offset_part:
                    # Extract number of weeks - handle patterns like "1_WEEK", "2_WEEKS"
                    match = re.search(r'(\d+)_WEEKS?', offset_part)
                    if match:
                        weeks = int(match.group(1))
                        delta = timedelta(weeks=weeks)
                    else:
                        delta = timedelta(weeks=1)  # Default 1 week
                else:
                    # Default to 2 days if pattern doesn't match
                    delta = timedelta(days=2)
                
                # Apply the delta (add or subtract)
                if is_plus:
                    result_time = now + delta
                else:
                    result_time = now - delta
                
                return result_time.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
                
            except (ValueError, IndexError):
                # If parsing fails, return appropriate default
                now = datetime.utcnow()
                if is_plus:
                    result_time = now + timedelta(days=2)
                else:
                    result_time = now - timedelta(days=2)
                return result_time.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
        else:
            return response
    else:
        return response

# Helper functions for robust string matching
def normalize_search_term(term: str) -> str:
    """Normalize search term for consistent matching."""
    if not term:
        return ""
    return term.lower().strip()

def contains_keywords(text: str, keywords: List[str]) -> bool:
    """Check if text contains any of the specified keywords (case-insensitive)."""
    if not text or not keywords:
        return False
    normalized_text = normalize_search_term(text)
    return any(normalize_search_term(keyword) in normalized_text for keyword in keywords)

def matches_product_pattern(search_term: str, patterns: List[str]) -> bool:
    """Check if search term matches any of the product patterns."""
    if not search_term:
        return False
    normalized_term = normalize_search_term(search_term)
    return any(normalize_search_term(pattern) == normalized_term for pattern in patterns)

def find_product_by_keywords(search_term: str, keyword_mappings: Dict[str, List[str]]) -> Optional[str]:
    """Find product key by checking if search term contains required keywords."""
    if not search_term:
        return None
    
    normalized_term = normalize_search_term(search_term)
    
    for product_key, keywords in keyword_mappings.items():
        if contains_keywords(normalized_term, keywords):
            return product_key
    
    return None

def load_json(filename: str) -> Dict[str, Any]:
    """Load JSON data from database file."""
    try:
        filepath = os.path.join(DB_PATH, filename)
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.warning(f"Database file not found: {filename}")
        return {}
    except json.JSONDecodeError:
        logger.error(f"Invalid JSON in file: {filename}")
        return {} 
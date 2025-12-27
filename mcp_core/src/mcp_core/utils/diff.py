"""Utility for calculating deep differences between database states."""

from typing import Any
from ..models.validation_models import DiffItem


def calculate_deep_diff(obj1: Any, obj2: Any, path: str = "root") -> list[DiffItem]:
    """
    Calculate deep diff between two objects.
    Returns list of DiffItem objects.
    
    Args:
        obj1: First object (usually result)
        obj2: Second object (usually golden)
        path: Current path in the object tree
    
    Returns:
        List of DiffItem objects describing differences
    """
    differences: list[DiffItem] = []
    
    # Handle None cases
    if obj1 is None and obj2 is None:
        return differences
    if obj1 is None:
        differences.append(DiffItem(
            path=path,
            type="result is None, golden is not",
            result=obj1,
            golden=type(obj2).__name__
        ))
        return differences
    if obj2 is None:
        differences.append(DiffItem(
            path=path,
            type="result is not None, golden is None",
            result=type(obj1).__name__,
            golden=obj2
        ))
        return differences
    
    # Handle type mismatch
    if type(obj1) != type(obj2):
        differences.append(DiffItem(
            path=path,
            type="type mismatch",
            result=type(obj1).__name__,
            golden=type(obj2).__name__
        ))
        return differences
    
    # Handle dictionaries
    if isinstance(obj1, dict):
        all_keys = set(obj1.keys()) | set(obj2.keys())
        
        for key in sorted(all_keys):
            key_path = f"{path}.{key}" if path != "root" else key
            
            if key not in obj1:
                differences.append(DiffItem(
                    path=key_path,
                    type="missing in result (present in golden)"
                ))
            elif key not in obj2:
                differences.append(DiffItem(
                    path=key_path,
                    type="present in result (missing in golden)"
                ))
            else:
                differences.extend(calculate_deep_diff(obj1[key], obj2[key], key_path))
    
    # Handle lists
    elif isinstance(obj1, list):
        if len(obj1) != len(obj2):
            differences.append(DiffItem(
                path=path,
                type="length mismatch",
                result=len(obj1),
                golden=len(obj2)
            ))
        
        max_len = max(len(obj1), len(obj2))
        for i in range(max_len):
            item_path = f"{path}[{i}]"
            
            if i >= len(obj1):
                differences.append(DiffItem(
                    path=item_path,
                    type="missing in result (present in golden)"
                ))
            elif i >= len(obj2):
                differences.append(DiffItem(
                    path=item_path,
                    type="present in result (missing in golden)"
                ))
            else:
                differences.extend(calculate_deep_diff(obj1[i], obj2[i], item_path))
    
    # Handle primitive types
    else:
        if obj1 != obj2:
            differences.append(DiffItem(
                path=path,
                type="value mismatch",
                result=obj1,
                golden=obj2
            ))
    
    return differences



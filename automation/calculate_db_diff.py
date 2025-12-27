#!/usr/bin/env python3
"""
Script to calculate deep diff between result_db_state and golden_db_state
from test results JSON file.

Usage:
    python calculate_db_diff.py --file_path <path_to_json> --index <result_index>
    
Example:
    python calculate_db_diff.py --file_path downloads/output\ 3.json --index 3
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict


def load_json_file(file_path: str) -> list:
    """Load JSON file and return parsed data."""
    path = Path(file_path)
    
    if not path.exists():
        print(f"Error: File not found: {file_path}", file=sys.stderr)
        sys.exit(1)
    
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if not isinstance(data, list):
            print(f"Error: Expected JSON array at root, got {type(data).__name__}", file=sys.stderr)
            sys.exit(1)
        
        return data
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON file: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        sys.exit(1)


def extract_db_states(data: list, index: int) -> tuple[Dict[str, Any], Dict[str, Any]]:
    """Extract result_db_state and golden_db_state from data at given index."""
    if index < 0 or index >= len(data):
        print(f"Error: Index {index} out of range. Valid range: 0-{len(data)-1}", file=sys.stderr)
        sys.exit(1)
    
    item = data[index]
    
    try:
        toloka_proxy = item['test_context']['effects']['toloka_proxy']
        result_db_state = toloka_proxy.get('result_db_state', {})
        golden_db_state = toloka_proxy.get('golden_db_state', {})
        
        return result_db_state, golden_db_state
    except KeyError as e:
        print(f"Error: Missing expected key in data structure: {e}", file=sys.stderr)
        print(f"Available keys at index {index}: {list(item.keys())}", file=sys.stderr)
        sys.exit(1)


class Difference:
    """Represents a single difference between two values."""
    def __init__(self, path: str, diff_type: str, result_value: Any = None, golden_value: Any = None):
        self.path = path
        self.diff_type = diff_type
        self.result_value = result_value
        self.golden_value = golden_value
    
    def to_string_lines(self) -> list[str]:
        """Convert to list of lines for display."""
        lines = [f"{self.path}: {self.diff_type}"]
        if self.result_value is not None or self.golden_value is not None:
            lines.append(f"  result:  {repr(self.result_value)}")
            lines.append(f"  golden:  {repr(self.golden_value)}")
        return lines
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON output."""
        return {
            "path": self.path,
            "type": self.diff_type,
            "result": self.result_value,
            "golden": self.golden_value
        }


def deep_diff(obj1: Any, obj2: Any, path: str = "root") -> list[Difference]:
    """
    Calculate deep diff between two objects.
    Returns list of Difference objects.
    """
    differences = []
    
    # Handle None cases
    if obj1 is None and obj2 is None:
        return differences
    if obj1 is None:
        differences.append(Difference(path, "result is None, golden is not", obj1, type(obj2).__name__))
        return differences
    if obj2 is None:
        differences.append(Difference(path, "result is not None, golden is None", type(obj1).__name__, obj2))
        return differences
    
    # Handle type mismatch
    if type(obj1) != type(obj2):
        differences.append(Difference(path, "type mismatch", type(obj1).__name__, type(obj2).__name__))
        return differences
    
    # Handle dictionaries
    if isinstance(obj1, dict):
        all_keys = set(obj1.keys()) | set(obj2.keys())
        
        for key in sorted(all_keys):
            key_path = f"{path}.{key}" if path != "root" else key
            
            if key not in obj1:
                differences.append(Difference(key_path, "missing in result (present in golden)"))
            elif key not in obj2:
                differences.append(Difference(key_path, "present in result (missing in golden)"))
            else:
                differences.extend(deep_diff(obj1[key], obj2[key], key_path))
    
    # Handle lists
    elif isinstance(obj1, list):
        if len(obj1) != len(obj2):
            differences.append(Difference(path, "length mismatch", len(obj1), len(obj2)))
        
        max_len = max(len(obj1), len(obj2))
        for i in range(max_len):
            item_path = f"{path}[{i}]"
            
            if i >= len(obj1):
                differences.append(Difference(item_path, "missing in result (present in golden)"))
            elif i >= len(obj2):
                differences.append(Difference(item_path, "present in result (missing in golden)"))
            else:
                differences.extend(deep_diff(obj1[i], obj2[i], item_path))
    
    # Handle primitive types
    else:
        if obj1 != obj2:
            differences.append(Difference(path, "value mismatch", obj1, obj2))
    
    return differences


def print_summary(result_db: Dict, golden_db: Dict):
    """Print summary information about the database states."""
    print("=" * 80)
    print("DATABASE STATE SUMMARY")
    print("=" * 80)
    
    print("\nResult DB State:")
    if isinstance(result_db, dict):
        print(f"  Tables: {len(result_db)}")
        for table_name, records in result_db.items():
            if isinstance(records, list):
                print(f"    {table_name}: {len(records)} records")
    else:
        print(f"  Type: {type(result_db).__name__}")
    
    print("\nGolden DB State:")
    if isinstance(golden_db, dict):
        print(f"  Tables: {len(golden_db)}")
        for table_name, records in golden_db.items():
            if isinstance(records, list):
                print(f"    {table_name}: {len(records)} records")
    else:
        print(f"  Type: {type(golden_db).__name__}")
    
    print()


def print_differences(differences: list[Difference]):
    """Print differences in a readable format."""
    print("=" * 80)
    print("DIFFERENCES")
    print("=" * 80)
    
    if not differences:
        print("\n✓ No differences found! Result DB matches Golden DB perfectly.")
    else:
        print(f"\n✗ Found {len(differences)} difference(s):\n")
        for diff in differences:
            for line in diff.to_string_lines():
                print(line)
            print()  # Empty line between differences
    
    print()


def main():
    parser = argparse.ArgumentParser(
        description="Calculate deep diff between result_db_state and golden_db_state",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --file_path downloads/output\\ 3.json --index 3
  %(prog)s --file_path results.json --index 0
  %(prog)s -f data.json -i 5
        """
    )
    
    parser.add_argument(
        '--file_path', '-f',
        required=True,
        help='Path to JSON file containing test results'
    )
    
    parser.add_argument(
        '--index', '-i',
        required=True,
        type=int,
        help='Index of the result to analyze (0-based)'
    )
    
    parser.add_argument(
        '--no-summary',
        action='store_true',
        help='Skip printing summary information'
    )
    
    parser.add_argument(
        '--json-output',
        action='store_true',
        help='Output differences as JSON instead of human-readable format'
    )
    
    args = parser.parse_args()
    
    # Load data
    data = load_json_file(args.file_path)
    print(f"Loaded {len(data)} results from {args.file_path}")
    print(f"Analyzing result at index {args.index}")
    print()
    
    # Extract database states
    result_db, golden_db = extract_db_states(data, args.index)
    
    # Print summary
    if not args.no_summary:
        print_summary(result_db, golden_db)
    
    # Calculate differences
    differences = deep_diff(result_db, golden_db)
    
    # Output results
    if args.json_output:
        output = {
            "index": args.index,
            "total_differences": len(differences),
            "differences": [diff.to_dict() for diff in differences],
            "match": len(differences) == 0
        }
        print(json.dumps(output, indent=2))
    else:
        print_differences(differences)
    
    # Exit with appropriate code
    sys.exit(0 if len(differences) == 0 else 1)


if __name__ == "__main__":
    main()


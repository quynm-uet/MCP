#!/usr/bin/env python3
"""
Script to restore test case files from grouped tool JSON files.
This script can extract complete test cases from the enhanced tool JSON files 
created by group_tools.py.

Usage:
    python restore_testcases.py <tool_json_file_or_dir> <output_dir> [--deduplicate]

Examples:
    # Restore from a single tool file
    python restore_testcases.py ./output/Get_Claims_Status.json ./restored_test_cases
    
    # Restore from all tool files in a directory
    python restore_testcases.py ./output ./restored_test_cases
    
    # Restore with deduplication (recommended when processing multiple tool files)
    python restore_testcases.py ./output ./restored_test_cases --deduplicate
"""

import json
import sys
import argparse
from pathlib import Path
from typing import Dict, List, Any, Set, Optional


def load_tool_json(file_path: Path) -> Optional[Dict[str, Any]]:
    """Load a tool JSON file."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return None


def extract_test_cases(tool_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Extract complete test cases from tool data."""
    test_cases = []
    
    tool_name = tool_data.get("tool_name", "Unknown")
    usages = tool_data.get("usages", [])
    
    for usage in usages:
        complete_test_case = usage.get("complete_test_case")
        if complete_test_case:
            test_cases.append(complete_test_case)
        else:
            print(f"Warning: No complete test case found in usage for tool {tool_name}")
    
    return test_cases


def save_test_case(test_case: Dict[str, Any], output_dir: Path) -> bool:
    """Save a single test case to a JSON file."""
    test_case_id = test_case.get("test_case_id")
    if not test_case_id:
        print(f"Warning: Test case missing test_case_id, skipping")
        return False
    
    output_file = output_dir / f"{test_case_id}.json"
    
    try:
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(test_case, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving test case {test_case_id}: {e}")
        return False


def process_single_tool_file(tool_file: Path, output_dir: Path, seen_test_cases: Set[str]) -> Dict[str, int]:
    """Process a single tool JSON file and extract test cases."""
    stats = {"processed": 0, "extracted": 0, "saved": 0, "duplicates": 0}
    
    print(f"Processing tool file: {tool_file}")
    
    tool_data = load_tool_json(tool_file)
    if not tool_data:
        return stats
    
    stats["processed"] = 1
    
    test_cases = extract_test_cases(tool_data)
    stats["extracted"] = len(test_cases)
    
    for test_case in test_cases:
        test_case_id = test_case.get("test_case_id")
        
        if test_case_id in seen_test_cases:
            stats["duplicates"] += 1
            continue
        
        if save_test_case(test_case, output_dir):
            stats["saved"] += 1
            seen_test_cases.add(test_case_id)
    
    return stats


def process_tool_directory(tool_dir: Path, output_dir: Path, deduplicate: bool) -> Dict[str, int]:
    """Process all tool JSON files in a directory."""
    total_stats = {"processed": 0, "extracted": 0, "saved": 0, "duplicates": 0}
    seen_test_cases: Set[str] = set() if deduplicate else set()
    
    # Find all JSON files in the directory
    json_files = list(tool_dir.glob("*.json"))
    
    if not json_files:
        print(f"No JSON files found in '{tool_dir}'")
        return total_stats
    
    print(f"Found {len(json_files)} tool JSON files to process")
    
    for json_file in json_files:
        stats = process_single_tool_file(json_file, output_dir, seen_test_cases)
        
        # Aggregate stats
        for key in total_stats:
            total_stats[key] += stats[key]
    
    return total_stats


def validate_tool_json_format(tool_data: Dict[str, Any]) -> bool:
    """Validate that the JSON file has the expected enhanced tool format."""
    required_fields = ["tool_name", "usages"]
    
    for field in required_fields:
        if field not in tool_data:
            return False
    
    # Check if usages have the expected structure
    usages = tool_data.get("usages", [])
    if not isinstance(usages, list):
        return False
    
    for usage in usages:
        if not isinstance(usage, dict):
            return False
        if "complete_test_case" not in usage:
            return False
    
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Restore test case files from grouped tool JSON files"
    )
    parser.add_argument(
        "input_path", 
        help="Path to tool JSON file or directory containing tool JSON files"
    )
    parser.add_argument(
        "output_dir", 
        help="Path to output directory for restored test case files"
    )
    parser.add_argument(
        "--deduplicate",
        action="store_true",
        help="Skip duplicate test cases (recommended when processing multiple tool files)"
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate tool JSON format before processing"
    )

    args = parser.parse_args()

    input_path = Path(args.input_path)
    output_dir = Path(args.output_dir)
    deduplicate = args.deduplicate
    validate = args.validate

    if not input_path.exists():
        print(f"Error: Input path '{input_path}' does not exist")
        sys.exit(1)

    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Restoring test cases to: {output_dir}")
    if deduplicate:
        print("Deduplication enabled - duplicate test cases will be skipped")

    # Process input
    if input_path.is_file():
        # Single tool file
        if validate:
            tool_data = load_tool_json(input_path)
            if tool_data and not validate_tool_json_format(tool_data):
                print(f"Error: '{input_path}' does not have the expected enhanced tool JSON format")
                sys.exit(1)
        
        seen_test_cases: Set[str] = set()
        stats = process_single_tool_file(input_path, output_dir, seen_test_cases)
        
    elif input_path.is_dir():
        # Directory of tool files
        if validate:
            print("Validating tool JSON files...")
            json_files = list(input_path.glob("*.json"))
            invalid_files = []
            
            for json_file in json_files:
                tool_data = load_tool_json(json_file)
                if tool_data and not validate_tool_json_format(tool_data):
                    invalid_files.append(json_file)
            
            if invalid_files:
                print(f"Error: The following files do not have the expected enhanced tool JSON format:")
                for invalid_file in invalid_files:
                    print(f"  - {invalid_file}")
                sys.exit(1)
        
        stats = process_tool_directory(input_path, output_dir, deduplicate)
        
    else:
        print(f"Error: '{input_path}' is neither a file nor a directory")
        sys.exit(1)

    # Print summary
    print("\nRestoration complete!")
    print(f"Tool files processed: {stats['processed']}")
    print(f"Test cases extracted: {stats['extracted']}")
    print(f"Test cases saved: {stats['saved']}")
    
    if stats['duplicates'] > 0:
        print(f"Duplicate test cases skipped: {stats['duplicates']}")
    
    if stats['saved'] > 0:
        print(f"Restored test cases saved to: {output_dir}")
    else:
        print("No test cases were restored.")


if __name__ == "__main__":
    main() 
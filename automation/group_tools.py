#!/usr/bin/env python3
"""
Script to process test case files and group them by tool name.

Usage:
    python group_tools.py <test_case_dir> <output_dir> [--tool-name TOOL_NAME]

Example:
    python group_tools.py ./test_cases ./output
    python group_tools.py ./test_cases ./output --tool-name Get_Account_Info
"""

import json
import sys
import argparse
from pathlib import Path
from typing import Dict, List, Any, Optional


def load_test_case(file_path: Path) -> Optional[Dict[str, Any]]:
    """Load a test case JSON file."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return None


def process_test_case(test_case: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Process a single test case and extract tool interactions."""
    tool_interactions = []

    test_case_id = test_case.get("test_case_id")
    tool_interactions_data = test_case.get("tool_interactions", [])

    # Process each tool interaction (new structure)
    for interaction in tool_interactions_data:
        tool_interaction = {
            "tool_name": interaction.get("tool"),
            "test_case_id": test_case_id,
            "input": interaction.get("parameters", {}),
            "output": interaction.get("response", {}),
        }
        tool_interactions.append(tool_interaction)

    return tool_interactions


def group_by_tool(
    tool_interactions: List[Dict[str, Any]],
) -> Dict[str, List[Dict[str, Any]]]:
    """Group tool interactions by tool name."""
    grouped = {}

    for interaction in tool_interactions:
        tool_name = interaction.get("tool_name")
        if tool_name:
            if tool_name not in grouped:
                grouped[tool_name] = []
            grouped[tool_name].append(interaction)

    return grouped


def save_tool_files(
    grouped_interactions: Dict[str, List[Dict[str, Any]]], 
    output_dir: Path,
    specific_tool: Optional[str] = None
):
    """Save grouped tool interactions to separate JSON files."""
    output_dir.mkdir(parents=True, exist_ok=True)

    # If specific_tool is provided, only save that tool
    if specific_tool:
        if specific_tool in grouped_interactions:
            interactions = grouped_interactions[specific_tool]
            output_file = output_dir / f"{specific_tool}.json"
            
            try:
                with open(output_file, "w", encoding="utf-8") as f:
                    json.dump(interactions, f, indent=2, ensure_ascii=False)
                print(f"Created: {output_file} with {len(interactions)} interactions")
            except Exception as e:
                print(f"Error saving {output_file}: {e}")
        else:
            print(f"Warning: Tool '{specific_tool}' not found in test cases")
            print(f"Available tools: {list(grouped_interactions.keys())}")
        return

    # Save all tools if no specific tool is specified
    for tool_name, interactions in grouped_interactions.items():
        output_file = output_dir / f"{tool_name}.json"

        try:
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(interactions, f, indent=2, ensure_ascii=False)
            print(f"Created: {output_file} with {len(interactions)} interactions")
        except Exception as e:
            print(f"Error saving {output_file}: {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Process test case files and group by tool name"
    )
    parser.add_argument(
        "test_case_dir", 
        help="Path to directory containing test case JSON files"
    )
    parser.add_argument(
        "output_dir", 
        help="Path to output directory for grouped tool files"
    )
    parser.add_argument(
        "--tool-name",
        help="Process only the specified tool name (optional)"
    )

    args = parser.parse_args()

    test_case_dir = Path(args.test_case_dir)
    output_dir = Path(args.output_dir)
    specific_tool = getattr(args, 'tool_name', None)

    if not test_case_dir.exists():
        print(f"Error: Test case directory '{test_case_dir}' does not exist")
        sys.exit(1)

    if not test_case_dir.is_dir():
        print(f"Error: '{test_case_dir}' is not a directory")
        sys.exit(1)

    # Find all JSON files in the test case directory
    json_files = list(test_case_dir.glob("*.json"))

    if not json_files:
        print(f"No JSON files found in '{test_case_dir}'")
        sys.exit(1)

    print(f"Found {len(json_files)} JSON files to process")
    if specific_tool:
        print(f"Processing only tool: {specific_tool}")

    all_tool_interactions = []

    # Process each test case file
    for json_file in json_files:
        print(f"Processing: {json_file}")
        test_case = load_test_case(json_file)

        if test_case:
            tool_interactions = process_test_case(test_case)
            all_tool_interactions.extend(tool_interactions)

    # Group by tool name
    grouped_interactions = group_by_tool(all_tool_interactions)

    if not grouped_interactions:
        print("No tool interactions found in any test cases")
        sys.exit(1)

    # Save grouped interactions to separate files
    save_tool_files(grouped_interactions, output_dir, specific_tool)

    print("\nProcessing complete!")
    print(f"Output directory: {output_dir}")
    
    if specific_tool:
        if specific_tool in grouped_interactions:
            tool_interaction_count = len(grouped_interactions[specific_tool])
            print(f"Tool '{specific_tool}' interactions processed: {tool_interaction_count}")
        else:
            print(f"Tool '{specific_tool}' not found")
    else:
        print(f"Total tool interactions processed: {len(all_tool_interactions)}")
        print(f"Tools found: {list(grouped_interactions.keys())}")


if __name__ == "__main__":
    main()

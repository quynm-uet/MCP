#!/usr/bin/env python3
"""
Script to enhance tool files with full test case descriptions.

This script reads each tool file from the tools/ directory, and for each array item
that references a test_case_id, it loads the corresponding TC-*.json file and adds
the full test case description to create enhanced tool documentation.
"""

import json
import os
import glob


def load_test_case(test_case_id, test_cases_dir):
    """Load a test case JSON file by its ID."""
    test_case_file = os.path.join(test_cases_dir, f"{test_case_id}.json")
    if os.path.exists(test_case_file):
        with open(test_case_file, "r", encoding="utf-8") as f:
            return json.load(f)
    else:
        print(f"Warning: Test case file {test_case_file} not found")
        return None


def enhance_tool_file(tool_file_path, test_cases_dir, output_dir):
    """Enhance a single tool file with full test case descriptions."""
    print(f"Processing {tool_file_path}...")

    # Load the tool file
    with open(tool_file_path, "r", encoding="utf-8") as f:
        tool_data = json.load(f)

    # Process each item in the array
    enhanced_data = []
    for item in tool_data:
        enhanced_item = item.copy()

        # Get the test case ID
        test_case_id = item.get("test_case_id")
        if test_case_id:
            # Load the full test case
            test_case = load_test_case(test_case_id, test_cases_dir)
            if test_case:
                # Add the full test case description
                enhanced_item["full_test_case"] = test_case

        enhanced_data.append(enhanced_item)

    # Write the enhanced file
    tool_filename = os.path.basename(tool_file_path)
    output_file = os.path.join(output_dir, f"enhanced_{tool_filename}")

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(enhanced_data, f, indent=2, ensure_ascii=False)

    print(f"Created enhanced file: {output_file}")


def main():
    # Set up paths
    base_dir = "internal_healthcare_agent/test_cases"
    tools_dir = os.path.join(base_dir, "tools")
    test_cases_dir = base_dir
    output_dir = os.path.join(base_dir, "enhanced_tools")

    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    # Get all tool files
    tool_files = glob.glob(os.path.join(tools_dir, "*.json"))

    if not tool_files:
        print(f"No tool files found in {tools_dir}")
        return

    print(f"Found {len(tool_files)} tool files to process")

    # Process each tool file
    for tool_file in tool_files:
        try:
            enhance_tool_file(tool_file, test_cases_dir, output_dir)
        except Exception as e:
            print(f"Error processing {tool_file}: {e}")

    print(f"\nAll enhanced tool files have been created in: {output_dir}")


if __name__ == "__main__":
    main()

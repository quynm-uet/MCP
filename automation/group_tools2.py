#!/usr/bin/env python3
"""
Script to process test case files and group them by tool name.
Enhanced version includes tool metadata from catalog and complete test case data.

Usage:
    python group_tools.py <test_case_dir> <output_dir> [--tool-name TOOL_NAME] [--catalog-file CATALOG_FILE]

Example:
    python group_tools.py ./test_cases ./output
    python group_tools.py ./test_cases ./output --tool-name Get_Account_Info
    python group_tools.py ./test_cases ./output --catalog-file ./test_cases/tool_catalog.tsv
"""

import json
import sys
import argparse
import csv
from pathlib import Path
from typing import Dict, List, Any, Optional


def load_tool_catalog(catalog_path: Optional[Path]) -> Dict[str, Dict[str, Any]]:
    """Load tool catalog from TSV file and return tool metadata by tool name."""
    tool_catalog = {}
    
    if not catalog_path:
        return tool_catalog
        
    if not catalog_path.exists():
        print(f"Warning: Tool catalog file '{catalog_path}' not found")
        return tool_catalog
    
    try:
        with open(catalog_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f, delimiter='\t')
            for row in reader:
                tool_id = row.get('Tool_ID', '').strip()
                if tool_id:
                    # Parse JSON schemas if they exist
                    input_schema = row.get('Input JSON Schema', '')
                    output_schema = row.get('Output JSON Schema', '')
                    
                    try:
                        input_schema = json.loads(input_schema) if input_schema else {}
                    except json.JSONDecodeError:
                        input_schema = input_schema  # Keep as string if not valid JSON
                    
                    try:
                        output_schema = json.loads(output_schema) if output_schema else {}
                    except json.JSONDecodeError:
                        output_schema = output_schema  # Keep as string if not valid JSON
                    
                    tool_catalog[tool_id] = {
                        "purpose": row.get('Purpose', '').strip(),
                        "connector_type": row.get('Connector Type', '').strip(),
                        "input_schema": input_schema,
                        "output_schema": output_schema,
                        "row_status": row.get('Row_Status', '').strip(),
                        "used_in_test_cases": row.get('Used_In_Test_Cases', '').strip(),
                        "sme_name": row.get('SME_Name', '').strip(),
                        "change_rationale": row.get('Change_Rationale', '').strip(),
                    }
        
        print(f"Loaded {len(tool_catalog)} tools from catalog: {catalog_path}")
        
    except Exception as e:
        print(f"Error loading tool catalog from {catalog_path}: {e}")
    
    return tool_catalog


def find_catalog_file(test_case_dir: Path) -> Optional[Path]:
    """Try to find tool catalog file in common locations."""
    # Common catalog file locations
    catalog_locations = [
        test_case_dir / "tool_catalog.tsv",
        test_case_dir / "tools" / "tool_catalog.tsv", 
        test_case_dir / "tools_catalog.tsv",
        test_case_dir.parent / "test_cases" / "tool_catalog.tsv",
        test_case_dir.parent / "test_cases" / "tools" / "tool_catalog.tsv",
    ]
    
    for catalog_path in catalog_locations:
        if catalog_path.exists():
            print(f"Found tool catalog: {catalog_path}")
            return catalog_path
    
    return None


def load_test_case(file_path: Path) -> Optional[Dict[str, Any]]:
    """Load a test case JSON file."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return None


def process_test_case(test_case: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Process a single test case and extract tool interactions with complete test case data."""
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
            "complete_test_case": test_case,  # Include complete test case for restoration
        }
        tool_interactions.append(tool_interaction)

    return tool_interactions


def group_by_tool(
    tool_interactions: List[Dict[str, Any]],
    tool_catalog: Dict[str, Dict[str, Any]]
) -> Dict[str, Dict[str, Any]]:
    """Group tool interactions by tool name with enhanced format."""
    grouped = {}

    for interaction in tool_interactions:
        tool_name = interaction.get("tool_name")
        if tool_name:
            if tool_name not in grouped:
                # Initialize tool entry with metadata and usages array
                tool_metadata = tool_catalog.get(tool_name, {})
                grouped[tool_name] = {
                    "tool_name": tool_name,
                    "tool_metadata": tool_metadata,
                    "usages": []
                }
            
            # Add usage record (without tool_name since it's at top level)
            usage = {
                "test_case_id": interaction.get("test_case_id"),
                "input": interaction.get("input", {}),
                "output": interaction.get("output", {}),
                "complete_test_case": interaction.get("complete_test_case", {})
            }
            grouped[tool_name]["usages"].append(usage)

    return grouped


def save_tool_files(
    grouped_tools: Dict[str, Dict[str, Any]], 
    output_dir: Path,
    specific_tool: Optional[str] = None
):
    """Save grouped tool data to separate JSON files."""
    output_dir.mkdir(parents=True, exist_ok=True)

    # If specific_tool is provided, only save that tool
    if specific_tool:
        if specific_tool in grouped_tools:
            tool_data = grouped_tools[specific_tool]
            output_file = output_dir / f"{specific_tool}.json"
            
            try:
                with open(output_file, "w", encoding="utf-8") as f:
                    json.dump(tool_data, f, indent=2, ensure_ascii=False)
                usage_count = len(tool_data.get("usages", []))
                print(f"Created: {output_file} with {usage_count} usages")
            except Exception as e:
                print(f"Error saving {output_file}: {e}")
        else:
            print(f"Warning: Tool '{specific_tool}' not found in test cases")
            print(f"Available tools: {list(grouped_tools.keys())}")
        return

    # Save all tools if no specific tool is specified
    for tool_name, tool_data in grouped_tools.items():
        output_file = output_dir / f"{tool_name}.json"

        try:
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(tool_data, f, indent=2, ensure_ascii=False)
            usage_count = len(tool_data.get("usages", []))
            print(f"Created: {output_file} with {usage_count} usages")
        except Exception as e:
            print(f"Error saving {output_file}: {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Process test case files and group by tool name with enhanced metadata"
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
    parser.add_argument(
        "--catalog-file",
        help="Path to tool catalog TSV file (optional, will auto-detect if not provided)"
    )

    args = parser.parse_args()

    test_case_dir = Path(args.test_case_dir)
    output_dir = Path(args.output_dir)
    specific_tool = getattr(args, 'tool_name', None)
    catalog_file = Path(args.catalog_file) if args.catalog_file else None

    if not test_case_dir.exists():
        print(f"Error: Test case directory '{test_case_dir}' does not exist")
        sys.exit(1)

    if not test_case_dir.is_dir():
        print(f"Error: '{test_case_dir}' is not a directory")
        sys.exit(1)

    # Load tool catalog
    if not catalog_file:
        catalog_file = find_catalog_file(test_case_dir)
    
    tool_catalog = load_tool_catalog(catalog_file)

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

    # Group by tool name with enhanced format
    grouped_tools = group_by_tool(all_tool_interactions, tool_catalog)

    if not grouped_tools:
        print("No tool interactions found in any test cases")
        sys.exit(1)

    # Save grouped tool data to separate files
    save_tool_files(grouped_tools, output_dir, specific_tool)

    print("\nProcessing complete!")
    print(f"Output directory: {output_dir}")
    
    if specific_tool:
        if specific_tool in grouped_tools:
            usage_count = len(grouped_tools[specific_tool].get("usages", []))
            print(f"Tool '{specific_tool}' usages processed: {usage_count}")
        else:
            print(f"Tool '{specific_tool}' not found")
    else:
        total_usages = sum(len(tool_data.get("usages", [])) for tool_data in grouped_tools.values())
        print(f"Total tool usages processed: {total_usages}")
        print(f"Tools found: {list(grouped_tools.keys())}")
        
        # Show tools with and without catalog metadata
        tools_with_metadata = [name for name, data in grouped_tools.items() if data.get("tool_metadata")]
        tools_without_metadata = [name for name, data in grouped_tools.items() if not data.get("tool_metadata")]
        
        if tools_with_metadata:
            print(f"Tools with catalog metadata: {len(tools_with_metadata)}")
        if tools_without_metadata:
            print(f"Tools without catalog metadata: {len(tools_without_metadata)} - {tools_without_metadata}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Script to process golden_path.tsv and create individual JSON files for each test case.
"""

import csv
import json
import os
import re
import ast
import argparse
from typing import Dict, List, Any


def parse_tools_called(
    tools_called_str: str, input_data: str, output_data: str
) -> List[Dict[str, Any]]:
    """
    Parse the Tools_Called field and transform it into the required array format.
    Each tool should have a structure with "tool" and "parameters" fields.
    """
    if not tools_called_str or tools_called_str.strip() == "":
        return []

    # Split by semicolon and clean up
    tools = [
        tool.strip()
        for tool in re.split(r"[,\s;\n]+", tools_called_str)
        if tool.strip()
    ]

    # Parse the input data to get parameters for each tool
    input_params = parse_json_field(input_data)
    output_responses = parse_responses(output_data)

    result = []
    for i, tool in enumerate(tools):
        # Get parameters for this tool (assuming they're in order)
        parameters = {}
        response = {}
        try:
            if isinstance(input_params, list) and i < len(input_params):
                parameters = input_params[i]
                if i >= len(output_responses):
                    print(
                        f"Warning: No response for tool {tool} at index {i}. output_responses has {len(output_responses)} items: {output_responses}"
                    )
                    response = {}
                else:
                    response = output_responses[i]
            elif isinstance(input_params, dict):
                # If it's a single dict, use it for the first tool
                if i == 0:
                    parameters = input_params
                    if len(output_responses) > 0:
                        response = output_responses[0]
                    else:
                        print(f"Warning: No responses available for tool {tool}")
                        response = {}
        except IndexError as e:
            print(f"IndexError in parse_tools_called for tool {tool} at index {i}: {e}")
            print(f"  tools: {tools}")
            print(f"  input_params: {input_params}")
            print(f"  output_responses: {output_responses}")
            response = {}

        result.append({"tool": tool, "parameters": parameters, "response": response})

    return result


def create_detailed_steps(
    generated_step_by_step: str, called_tools: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Create detailed steps by parsing tool calls from the generated_step_by_step field.
    Each step is included, with tool_call only if present.
    """
    if not generated_step_by_step or generated_step_by_step.strip() == "":
        return []

    tool_calls_idx = 0

    # Updated splitting logic to handle steps on a single line separated by numbers and periods (e.g., '1. ... 2. ...')
    steps = re.split(r"\s(?=\d+\.)", generated_step_by_step)
    steps = [s.strip() for s in steps if s.strip()]

    detailed_steps = []
    for i, step_text in enumerate(steps):
        # Look for a tool call in this step
        tool_call_match = re.search(r"Invoke\s+([A-Za-z_]+)\s*\(([^)]*)\)", step_text)
        step = {"step_number": i + 1, "description": step_text}
        if tool_call_match:
            try:
                if tool_calls_idx >= len(called_tools):
                    print(f"IndexError in create_detailed_steps: tool_calls_idx {tool_calls_idx} >= len(called_tools) {len(called_tools)}")
                    print(f"  step_text: {step_text}")
                    print(f"  called_tools: {called_tools}")
                else:
                    tool_name = called_tools[tool_calls_idx]["tool"]
                    parameters = called_tools[tool_calls_idx]["parameters"]
                    # Get response for this tool call
                    response = called_tools[tool_calls_idx]["response"]
                    step["tool_call"] = {
                        "tool": tool_name,
                        "parameters": parameters,
                        "response": response,
                    }
                tool_calls_idx += 1
            except (IndexError, KeyError) as e:
                print(f"Error in create_detailed_steps for step {i}: {e}")
                print(f"  tool_calls_idx: {tool_calls_idx}")
                print(f"  called_tools length: {len(called_tools)}")
                print(f"  step_text: {step_text}")
        detailed_steps.append(step)
    return detailed_steps


def parse_tool_parameters(params_str: str) -> Dict[str, Any]:
    """
    Parse tool parameters from a string like "param1='value1', param2='value2'"
    """
    parameters = {}

    if not params_str.strip():
        return parameters

    # Pattern to match parameter=value pairs
    pattern = r"(\w+)\s*=\s*'([^']*)'"

    matches = re.findall(pattern, params_str)

    for param_name, param_value in matches:
        # Try to convert to appropriate type
        if param_value.lower() in ["true", "false"]:
            parameters[param_name] = param_value.lower() == "true"
        elif param_value.isdigit():
            parameters[param_name] = int(param_value)
        elif param_value.replace(".", "").isdigit() and "." in param_value:
            parameters[param_name] = float(param_value)
        else:
            parameters[param_name] = param_value

    return parameters


def parse_json_field(field_str: str) -> Any:
    """
    Safely parse a JSON field, returning the original string if parsing fails.
    Tries JSON, then Python literal (ast.literal_eval).
    """
    if not field_str or field_str.strip() == "":
        return None
    try:
        return json.loads(field_str)
    except (json.JSONDecodeError, TypeError):
        try:
            return ast.literal_eval(field_str)
        except Exception:
            return field_str


def parse_responses(output_data: str) -> List[Any]:
    """
    Parse the output field to ensure it's always returned as an array of parsed JSON/Python objects.
    """
    if not output_data or output_data.strip() == "":
        return []
    # Try JSON, then Python literal
    try:
        parsed = json.loads(output_data)
        if isinstance(parsed, list):
            return parsed
        else:
            return [parsed]
    except (json.JSONDecodeError, TypeError):
        parsed = ast.literal_eval(output_data)
        if isinstance(parsed, list):
            return parsed
        else:
            return [parsed]


def load_user_test_cases_metadata(
    user_test_cases_path: str,
) -> Dict[str, Dict[str, str]]:
    """
    Load metadata (audience and category) from user_test_cases.tsv file.
    Returns a dictionary mapping TC_ID to metadata.
    """
    metadata = {}

    if not os.path.exists(user_test_cases_path):
        print(f"Warning: User test cases file not found at {user_test_cases_path}")
        return metadata

    try:
        with open(user_test_cases_path, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file, delimiter="\t")

            for row in reader:
                tc_id = row.get("TC_ID", "").strip()
                if tc_id:
                    metadata[tc_id] = {
                        "audience": row.get("Audience", ""),
                        "category": row.get("Category", ""),
                    }
    except Exception as e:
        print(f"Warning: Error reading user test cases file: {e}")

    return metadata


def process_golden_path_tsv(
    tsv_file_path: str, user_test_cases_path: str, output_dir: str = "test_cases", skip_filtering: bool = False
):
    """
    Process the golden_path.tsv file and create individual JSON files for each test case.
    """

    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    # Load metadata from user_test_cases.tsv
    metadata = load_user_test_cases_metadata(user_test_cases_path)

    with open(tsv_file_path, "r", encoding="utf-8") as file:
        # Read the TSV file
        reader = csv.DictReader(file, delimiter="\t")

        for row in reader:
            try:
                # Extract the test case ID first - check both TC_ID and tc_id
                test_case_id = row.get("TC_ID", "").strip() or row.get("tc_id", "").strip()
                if not test_case_id:
                    print(f"\033[93mSkipping row without TC_ID/tc_id: {dict(row)}\033[0m")
                    continue

                # Always check for empty output
                if not row.get("output", ""):
                    print(
                        f"\033[91mSkipping {test_case_id} because output is empty\033[0m"
                    )
                    continue
                
                # Check Row_Status and Tools_Validated only if filtering is not skipped
                if not skip_filtering and (
                    row.get("Row_Status") == "Broken"
                    or row.get("Tools_Validated") != "Yes"
                ):
                    print(
                        f"\033[91mSkipping {test_case_id} because of row_status: {row.get('Row_Status', '')} or tools_validated: {row.get('Tools_Validated', '')}\033[0m"
                    )
                    continue

                # Get metadata for this test case
                test_case_metadata = metadata.get(
                    test_case_id, {"audience": "", "category": ""}
                )

                # Select effective tools_called field (try Tools_Called first, then tools_called)
                effective_tools_called = row.get("Tools_Called")
                if not effective_tools_called or effective_tools_called.strip() == "":
                    effective_tools_called = row.get("tools_called")
                
                called_tools = parse_tools_called(
                    effective_tools_called, row.get("input"), row.get("output")
                )
                
                # Debug: Print original fields when called_tools is empty
                if not called_tools:
                    print(f"\n\033[93mDEBUG: {test_case_id} - called_tools is empty\033[0m")
                    print(f"  Tools_Called: {repr(row.get('Tools_Called'))}")
                    print(f"  tools_called: {repr(row.get('tools_called'))}")
                    print(f"  effective_tools_called: {repr(effective_tools_called)}")
                    print(f"  input: {repr(row.get('input'))}")
                    print(f"  output: {repr(row.get('output'))}")
                    print(f"  generated_step_by_step: {repr(row.get('generated_step_by_step'))}")
                    print()

                # Create the JSON structure with new format
                json_data = {
                    "test_case_id": test_case_id,
                    "metadata": {
                        "audience": test_case_metadata.get("audience", ""),
                        "category": test_case_metadata.get("category", ""),
                    },
                    "user_prompt": row.get("user_prompt"),
                    "expected_high_level_answer": row.get("hi_level_ans"),
                    "intent": row.get("Intent"),
                    "execution_flow": {
                        "tools_sequence": [t.get("tool") for t in called_tools],
                        "detailed_steps": create_detailed_steps(
                            row.get("generated_step_by_step"), called_tools
                        ),
                    },
                    "tool_interactions": called_tools,
                }

                # Create the output filename
                output_filename = f"{test_case_id}.json"
                output_path = os.path.join(output_dir, output_filename)

                # Write the JSON file
                with open(output_path, "w", encoding="utf-8") as json_file:
                    json.dump(json_data, json_file, indent=2, ensure_ascii=False)

                print(f"Created: {output_path}")
            except Exception as e:
                print(
                    f"\033[91mError processing row {test_case_id}: {e}\033[0m"
                )
                print(f"  Row data keys: {list(row.keys())}")
                print(f"  Tools_Called: {row.get('Tools_Called', 'N/A')}")
                print(f"  input: {row.get('input', 'N/A')[:100] if row.get('input') else 'N/A'}...")
                print(f"  output: {row.get('output', 'N/A')[:100] if row.get('output') else 'N/A'}...")
                continue


def main():
    """
    Main function to run the script.
    """
    # Set up command line argument parsing
    parser = argparse.ArgumentParser(
        description="Process golden_path.tsv and create individual JSON files for each test case."
    )
    parser.add_argument(
        "tsv_file_path", help="Path to the golden_path.tsv file to process"
    )
    parser.add_argument(
        "--user_test_cases",
        "-u",
        default="internal_healthcare_agent/test_cases/user_test_cases.tsv",
        help="Path to user_test_cases.tsv file for metadata (default: internal_healthcare_agent/test_cases/user_test_cases.tsv)",
    )
    parser.add_argument(
        "--output_dir",
        "-o",
        default="test_cases",
        help="Output directory for JSON files (default: test_cases)",
    )
    parser.add_argument(
        "--skip-filtering",
        action="store_true",
        help="Skip filtering rows by status (process all rows regardless of Row_Status, Tools_Validated, or empty output)",
    )

    args = parser.parse_args()

    try:
        process_golden_path_tsv(
            args.tsv_file_path, args.user_test_cases, args.output_dir, args.skip_filtering
        )
        print(
            f"\nProcessing complete! JSON files created in '{args.output_dir}' directory."
        )
    except FileNotFoundError:
        print(f"Error: Could not find the TSV file at {args.tsv_file_path}")


if __name__ == "__main__":
    main()

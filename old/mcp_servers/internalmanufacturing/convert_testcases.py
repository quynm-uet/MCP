#!/usr/bin/env python3
"""
Script to convert testcase definition files from current format to new format.
"""

import json
import os
import glob
from pathlib import Path

def convert_testcase(old_data):
    """Convert a single testcase from old format to new format."""
    
    # Extract basic fields that map directly
    new_data = {
        "test_case_id": old_data.get("test_case_id", ""),
        "metadata": {
            "audience": old_data.get("metadata", {}).get("audience", ""),
            "category": old_data.get("metadata", {}).get("category", "")
        },
        "user_prompt": old_data.get("user_prompt", ""),
        "expected_high_level_answer": old_data.get("expected_high_level_answer", ""),
        "intent": old_data.get("intent", "")
    }
    
    # Convert execution_flow
    old_execution_flow = old_data.get("execution_flow", {})
    new_execution_flow = {
        "tools_sequence": old_execution_flow.get("tools_sequence", []),
        "detailed_steps": []
    }
    
    # Convert detailed_steps
    old_steps = old_execution_flow.get("detailed_steps", [])
    for step in old_steps:
        new_step = {
            "step_number": step.get("step_number", 0),
            "description": step.get("description", ""),
            "tool_call": {}
        }
        
        # Extract tool call information from the step if it exists
        tool_calls = step.get("tool_calls", [])
        if tool_calls and len(tool_calls) > 0:
            # Take the first tool call for the main tool_call field
            first_call = tool_calls[0]
            call_info = first_call.get("call", {})
            new_step["tool_call"] = {
                "tool": call_info.get("tool", ""),
                "parameters": call_info.get("parameters", {}),
                "response": first_call.get("response", {})
            }
        
        new_execution_flow["detailed_steps"].append(new_step)
    
    new_data["execution_flow"] = new_execution_flow
    
    # Convert tool_interactions
    new_tool_interactions = []
    old_tool_interactions = old_data.get("tool_interactions", {})
    
    # Handle the case where tool_interactions has separate calls and responses arrays
    if "calls" in old_tool_interactions and "responses" in old_tool_interactions:
        calls = old_tool_interactions["calls"]
        responses = old_tool_interactions["responses"]
        
        # Match calls with responses by tool name and order
        for i, call in enumerate(calls):
            tool_name = call.get("tool", "")
            parameters = call.get("parameters", {})
            
            # Find matching response
            response = {}
            for resp in responses:
                if resp.get("tool") == tool_name:
                    response = resp.get("response", {})
                    break
            
            new_interaction = {
                "tool": tool_name,
                "parameters": parameters,
                "response": response
            }
            new_tool_interactions.append(new_interaction)
    
    # Handle alternative format where tool_interactions might be a list already
    elif isinstance(old_tool_interactions, list):
        for interaction in old_tool_interactions:
            new_interaction = {
                "tool": interaction.get("tool", ""),
                "parameters": interaction.get("parameters", {}),
                "response": interaction.get("response", {})
            }
            new_tool_interactions.append(new_interaction)
    
    new_data["tool_interactions"] = new_tool_interactions
    
    return new_data

def process_all_testcases():
    """Process all testcase definition files in the testcases directory."""
    
    testcases_dir = Path("testcases")
    if not testcases_dir.exists():
        print(f"Error: testcases directory not found at {testcases_dir}")
        return
    
    processed_count = 0
    error_count = 0
    
    # Find all testcase directories
    for testcase_dir in sorted(testcases_dir.iterdir()):
        if not testcase_dir.is_dir():
            continue
            
        testcase_def_file = testcase_dir / "testcase_definition.json"
        if not testcase_def_file.exists():
            print(f"Warning: No testcase_definition.json found in {testcase_dir}")
            continue
        
        try:
            print(f"Processing {testcase_def_file}...")
            
            # Read the old format file
            with open(testcase_def_file, 'r', encoding='utf-8') as f:
                old_data = json.load(f)
            
            # Convert to new format
            new_data = convert_testcase(old_data)
            
            # Write the new format file
            new_file_path = testcase_dir / "testcase_newformat.json"
            with open(new_file_path, 'w', encoding='utf-8') as f:
                json.dump(new_data, f, indent=2, ensure_ascii=False)
            
            print(f"✓ Converted {testcase_def_file} -> {new_file_path}")
            processed_count += 1
            
        except Exception as e:
            print(f"✗ Error processing {testcase_def_file}: {str(e)}")
            error_count += 1
    
    print(f"\nConversion complete!")
    print(f"Processed: {processed_count} files")
    print(f"Errors: {error_count} files")

if __name__ == "__main__":
    process_all_testcases() 
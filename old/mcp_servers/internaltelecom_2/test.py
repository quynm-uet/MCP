#!/usr/bin/env python3
"""
MCP Test Suite
============================

Comprehensive testing framework for manufacturing MCP tools with data processing and reporting capabilities.

Features:
---------
1. **Testcase Processing**: Consolidates all testcase_newformat.json files into:
   - alltestcases.json: Combined testcase repository
   - tooldef/{toolname}_input_output.json: Individual tool call/response patterns with test results

2. **Flexible Testing**: 
   - Test all tools: `python test.py`
   - Test specific tool: `python test.py --tool manage_sap_production`
   - Validates tool parameters and shows available tools for invalid names

3. **Comprehensive Reporting**:
   - Real-time console output with pass/fail status
   - Detailed JSON report (test_results.json) with statistics and metadata
   - Enhanced tool definition files with actual test success/failure data

4. **Tool Result Tracking**: Each tool call in tooldef/ files includes:
   - Original call parameters and expected responses
   - test_result: {"success": true/false, "error": "details", "details": "comparison"}
   - Detailed error messages for failed tests with expected vs actual comparisons

5. **Development Integration**: 
   - Replaces individual test_{toolname}.py files
   - Exit codes: 0 (all pass), 1 (failures detected)
   - Suitable for CI/CD pipelines and development workflows

Usage Examples:
---------------
python test.py                                    # Test all 20+ manufacturing tools
python test.py --tool manage_sap_production       # Test only SAP production tool
python test.py --tool invalid_name                # See list of available tools

Outputs:
--------
- alltestcases.json: All 112 testcase definitions
- tooldef/*.json: 20 tool files with input/output examples + test results
- test_results.json: Detailed test report with statistics
- Console: Real-time progress and summary
"""

import json
import os
import asyncio
import sys
import traceback
import argparse
import random
from pathlib import Path
from typing import Dict, List, Any, Tuple
from datetime import datetime
import importlib.util

# Add the src directory to the path
sys.path.append('src')

# Import the tools modules
try:
    from src.tools_part1 import *
    from src.tools_part2 import *
except ImportError as e:
    print(f"Warning: Could not import tools modules: {e}")
    print("Attempting alternative import method...")
    
    # Alternative import method
    try:
        spec1 = importlib.util.spec_from_file_location("tools_part1", "src/tools_part1.py")
        tools_part1 = importlib.util.module_from_spec(spec1)
        spec1.loader.exec_module(tools_part1)
        
        spec2 = importlib.util.spec_from_file_location("tools_part2", "src/tools_part2.py")
        tools_part2 = importlib.util.module_from_spec(spec2)
        spec2.loader.exec_module(tools_part2)
    except Exception as alt_e:
        print(f"Alternative import also failed: {alt_e}")

def process_testcases(test_results=None):
    """Process all testcase_definition.json files and create consolidated outputs."""
    import glob
    from collections import defaultdict
    
    print("Processing testcase definitions...")
    
    # Get all testcase.json files
    testcase_files = glob.glob("testcases/*/testcase.json")
    print(f"Found {len(testcase_files)} testcase definition files")
    
    all_testcases = []
    tool_data = defaultdict(list)  # Will store {tool_name: [{"call": {...}, "response": {...}}, ...]}
    
    # Create a lookup for test results if provided
    result_lookup = {}
    if test_results:
        for result in test_results:
            key = f"{result.test_case_id}:{result.tool_name}"
            if key not in result_lookup:
                result_lookup[key] = []
            result_lookup[key].append(result)
    
    # Process each testcase file (shuffled for randomized testing)
    testcase_files_copy = testcase_files.copy()
    random.shuffle(testcase_files_copy)
    for testcase_file in testcase_files_copy:
        try:
            with open(testcase_file, 'r', encoding='utf-8') as f:
                testcase = json.load(f)
            
            all_testcases.append(testcase)
            
            # Extract tool calls from tool_interactions section (new format)
            if 'tool_interactions' in testcase:
                tool_interactions = testcase['tool_interactions']
                
                # Handle new format where tool_interactions is a list of objects
                if isinstance(tool_interactions, list):
                    for interaction in tool_interactions:
                        tool_name = interaction.get('tool', '')
                        parameters = interaction.get('parameters', {})
                        response = interaction.get('response', {})
                        
                        # Create call format for compatibility
                        call = {
                            "tool": tool_name,
                            "parameters": parameters
                        }
                        
                        tool_entry = {
                            "testcase_id": testcase.get('test_case_id', 'unknown'),
                            "call": call,
                            "response": response
                        }
                        
                        # Add test result if available
                        if test_results:
                            key = f"{testcase.get('test_case_id', 'unknown')}:{tool_name}"
                            results = result_lookup.get(key, [])
                            if results:
                                tool_entry["test_result"] = {
                                    "success": results[0].success,
                                    "error": results[0].error,
                                    "details": results[0].details
                                }
                        
                        tool_data[tool_name].append(tool_entry)
                
                # Handle old format for backward compatibility
                else:
                    calls = tool_interactions.get('calls', [])
                    responses = tool_interactions.get('responses', [])
                    
                    # Match calls with responses by tool name
                    response_by_tool = {resp['tool']: resp['response'] for resp in responses}
                    
                    for call in calls:
                        tool_name = call['tool']
                        tool_response = response_by_tool.get(tool_name, {})
                        
                        tool_entry = {
                            "testcase_id": testcase.get('test_case_id', 'unknown'),
                            "call": call,
                            "response": tool_response
                        }
                        
                        # Add test result if available
                        if test_results:
                            key = f"{testcase.get('test_case_id', 'unknown')}:{tool_name}"
                            results = result_lookup.get(key, [])
                            if results:
                                tool_entry["test_result"] = {
                                    "success": results[0].success,
                                    "error": results[0].error,
                                    "details": results[0].details
                                }
                        
                        tool_data[tool_name].append(tool_entry)
            
            # NEW: Check execution_flow.tools_sequence (current format)
            if 'execution_flow' in testcase:
                execution_flow = testcase['execution_flow']
                tools_sequence = execution_flow.get('tools_sequence', [])
                expected_inputs = execution_flow.get('expected_inputs', [])
                expected_outputs = execution_flow.get('expected_outputs', [])
                
                if tools_sequence:
                    for i, tool_name in enumerate(tools_sequence):
                        if tool_name:  # Only process if tool name exists
                            parameters = expected_inputs[i] if i < len(expected_inputs) else {}
                            response = expected_outputs[i] if i < len(expected_outputs) else {}
                            
                            # Create call format for compatibility
                            call = {
                                "tool": tool_name,
                                "parameters": parameters
                            }
                            
                            tool_entry = {
                                "testcase_id": testcase.get('test_case_id', 'unknown'),
                                "call": call,
                                "response": response
                            }
                            
                            # Add test result if available
                            if test_results:
                                key = f"{testcase.get('test_case_id', 'unknown')}:{tool_name}"
                                results = result_lookup.get(key, [])
                                if results:
                                    tool_entry["test_result"] = {
                                        "success": results[0].success,
                                        "error": results[0].error,
                                        "details": results[0].details
                                    }
                            
                            tool_data[tool_name].append(tool_entry)
            
            # Also check execution_flow for tool calls (old format)
            if 'execution_flow' in testcase and 'detailed_steps' in testcase['execution_flow']:
                for step in testcase['execution_flow']['detailed_steps']:
                    # Handle new format where tool_call is directly in step
                    if 'tool_call' in step and step['tool_call']:
                        tool_call_info = step['tool_call']
                        tool_name = tool_call_info.get('tool', '')
                        if tool_name:  # Only process if tool name exists
                            parameters = tool_call_info.get('parameters', {})
                            response = tool_call_info.get('response', {})
                            
                            # Create call format for compatibility
                            call = {
                                "tool": tool_name,
                                "parameters": parameters
                            }
                            
                            tool_entry = {
                                "testcase_id": testcase.get('test_case_id', 'unknown'),
                                "step_number": step.get('step_number'),
                                "call": call,
                                "response": response
                            }
                            
                            # Add test result if available
                            if test_results:
                                key = f"{testcase.get('test_case_id', 'unknown')}:{tool_name}"
                                results = result_lookup.get(key, [])
                                if results:
                                    tool_entry["test_result"] = {
                                        "success": results[0].success,
                                        "error": results[0].error,
                                        "details": results[0].details
                                    }
                            
                            tool_data[tool_name].append(tool_entry)
                    
                    # Handle old format for backward compatibility
                    elif 'tool_calls' in step:
                        for tool_call_info in step['tool_calls']:
                            if 'call' in tool_call_info and 'response' in tool_call_info:
                                call = tool_call_info['call']
                                response = tool_call_info['response']
                                tool_name = call['tool']
                                
                                tool_entry = {
                                    "testcase_id": testcase.get('test_case_id', 'unknown'),
                                    "step_number": step.get('step_number'),
                                    "call": call,
                                    "response": response
                                }
                                
                                # Add test result if available
                                if test_results:
                                    key = f"{testcase.get('test_case_id', 'unknown')}:{tool_name}"
                                    results = result_lookup.get(key, [])
                                    if results:
                                        tool_entry["test_result"] = {
                                            "success": results[0].success,
                                            "error": results[0].error,
                                            "details": results[0].details
                                        }
                                
                                tool_data[tool_name].append(tool_entry)
                        
        except Exception as e:
            print(f"Error processing {testcase_file}: {e}")
            continue
    
    # Save combined testcases
    with open('alltestcases.json', 'w', encoding='utf-8') as f:
        json.dump(all_testcases, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(all_testcases)} testcases to alltestcases.json")
    
    # Create tooldef directory if it doesn't exist
    os.makedirs('tooldef', exist_ok=True)
    
    # Save individual tool files
    for tool_name, tool_entries in tool_data.items():
        output_file = f"tooldef/{tool_name}_input_output.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(tool_entries, f, indent=2, ensure_ascii=False)
    
    print(f"Processed {len(all_testcases)} testcases and extracted {len(tool_data)} unique tools to tooldef/ directory")

# Don't process testcases at startup anymore - will be done after testing

class TestResult:
    def __init__(self, test_case_id: str, tool_name: str, success: bool, error: str = None, details: str = None):
        self.test_case_id = test_case_id
        self.tool_name = tool_name
        self.success = success
        self.error = error
        self.details = details

class ManufacturingMCPTester:
    def __init__(self, target_tool=None):
        self.testcases_dir = Path("testcases")
        self.results: List[TestResult] = []
        self.tool_functions = self._get_tool_functions()
        self.testcase_metadata = {}  # Store testcase metadata for JSON report
        self.target_tool = target_tool  # Filter to test only this tool if specified
        
    def _get_tool_functions(self) -> Dict[str, Any]:
        """Get all available tool functions from the tools modules."""
        tools = {}
        
        # Get tools from both src.tools_part1 and src.tools_part2
        for module_name in ['src.tools_part1', 'src.tools_part2']:
            try:
                server_module = __import__(module_name, fromlist=[''])
                # Automatically detect all functions with @mcp.tool() decorator
                for attr_name in dir(server_module):
                    attr = getattr(server_module, attr_name)
                    if callable(attr) and not attr_name.startswith('_') and hasattr(attr, '__name__'):
                        # Check if it's likely an MCP tool (async function, not load_json)
                        if asyncio.iscoroutinefunction(attr) and attr_name not in ['load_json', 'main']:
                            tools[attr_name] = attr
            except Exception as e:
                print(f"Warning: Could not load tools from {module_name}: {e}")
            
        return tools
        
    def get_all_testcase_files(self) -> List[Path]:
        """Get all testcase.json files from the testcases directory."""
        testcase_files = []
        for item in self.testcases_dir.iterdir():
            if item.is_dir():
                testcase_file = item / "testcase.json"
                if testcase_file.exists():
                    testcase_files.append(testcase_file)
        # Return shuffled list instead of sorted for randomized testing
        random.shuffle(testcase_files)
        return testcase_files
    
    def load_testcase(self, filepath: Path) -> Dict[str, Any]:
        """Load a testcase definition from JSON file."""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            print(f"Error loading testcase {filepath}: Invalid JSON - {e}")
            return {}
        except Exception as e:
            print(f"Error loading testcase {filepath}: {e}")
            return {}
    
    async def execute_tool_call(self, tool_name: str, parameters: Dict[str, Any]) -> Tuple[bool, Any, str]:
        """Execute a tool call and return success status, result, and error message."""
        try:
            if tool_name not in self.tool_functions:
                return False, None, f"Tool '{tool_name}' not found in available tools"
            
            tool_func = self.tool_functions[tool_name]
            result = await tool_func(**parameters)
            return True, result, None
            
        except Exception as e:
            error_msg = f"Error executing {tool_name}: {str(e)}\n{traceback.format_exc()}"
            return False, None, error_msg
    
    def compare_responses(self, expected: Any, actual: Any, tolerance: float = 0.01) -> Tuple[bool, str]:
        """Compare expected and actual responses with detailed analysis."""
        try:
            return self._deep_compare(expected, actual, tolerance, "")
        except Exception as e:
            return False, f"Comparison error: {str(e)}"
    
    def _is_timestamp(self, value: str) -> bool:
        """Check if a string is a valid ISO 8601 timestamp."""
        if not isinstance(value, str):
            return False
        # Match common timestamp patterns: 2024-12-01T14:30:00Z, 2024-12-01T14:30:00.123Z
        import re
        timestamp_pattern = r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{3})?Z$'
        return bool(re.match(timestamp_pattern, value))
    
    def _is_recent_timestamp(self, value: str, minutes: int = 10) -> bool:
        """Check if a timestamp is within the last N minutes (default 10)."""
        if not self._is_timestamp(value):
            return False
        
        try:
            from datetime import datetime, timezone
            # Parse the timestamp
            if value.endswith('Z'):
                if '.' in value:
                    # Has milliseconds
                    parsed_time = datetime.strptime(value, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)
                else:
                    # No milliseconds
                    parsed_time = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            else:
                return False
            
            # Check if it's within the last N minutes
            now = datetime.now(timezone.utc)
            time_diff = (now - parsed_time).total_seconds() / 60  # Convert to minutes
            
            return 0 <= time_diff <= minutes
        except Exception:
            return False
    
    def _is_reasonable_future_timestamp(self, value: str, max_days: int = 30) -> bool:
        """Check if a timestamp is in the future but within reasonable bounds (default 30 days)."""
        if not self._is_timestamp(value):
            return False
        
        try:
            from datetime import datetime, timezone
            # Parse the timestamp
            if value.endswith('Z'):
                if '.' in value:
                    # Has milliseconds
                    parsed_time = datetime.strptime(value, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)
                else:
                    # No milliseconds
                    parsed_time = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            else:
                return False
            
            # Check if it's in the future but within reasonable bounds
            now = datetime.now(timezone.utc)
            time_diff = (parsed_time - now).total_seconds() / (60 * 60 * 24)  # Convert to days
            
            return 0 <= time_diff <= max_days
        except Exception:
            return False
    
    def _is_reasonable_past_timestamp(self, value: str, max_days: int = 30) -> bool:
        """Check if a timestamp is in the past but within reasonable bounds (default 30 days)."""
        if not self._is_timestamp(value):
            return False
        
        try:
            from datetime import datetime, timezone
            # Parse the timestamp
            if value.endswith('Z'):
                if '.' in value:
                    # Has milliseconds
                    parsed_time = datetime.strptime(value, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)
                else:
                    # No milliseconds
                    parsed_time = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            else:
                return False
            
            # Check if it's in the past but within reasonable bounds
            now = datetime.now(timezone.utc)
            time_diff = (now - parsed_time).total_seconds() / (60 * 60 * 24)  # Convert to days
            
            return 0 <= time_diff <= max_days
        except Exception:
            return False
    
    def _timestamps_within_range(self, timestamp1: str, timestamp2: str, minutes: int = 10) -> bool:
        """Check if two timestamps are within N minutes of each other."""
        if not (self._is_timestamp(timestamp1) and self._is_timestamp(timestamp2)):
            return False
        
        try:
            from datetime import datetime, timezone
            
            def parse_timestamp(ts: str) -> datetime:
                if '.' in ts:
                    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)
                else:
                    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            
            time1 = parse_timestamp(timestamp1)
            time2 = parse_timestamp(timestamp2)
            
            time_diff = abs((time1 - time2).total_seconds() / 60)  # Convert to minutes
            return time_diff <= minutes
            
        except Exception:
            return False
    
    def _deep_compare(self, expected: Any, actual: Any, tolerance: float, path: str) -> Tuple[bool, str]:
        """Recursively compare expected and actual values."""
        if type(expected) != type(actual):
            return False, f"Type mismatch at {path}: expected {type(expected)}, got {type(actual)}"
        
        if isinstance(expected, dict):
            for key in expected:
                if key not in actual:
                    return False, f"Missing key '{key}' at {path}"
                success, error = self._deep_compare(expected[key], actual[key], tolerance, f"{path}.{key}")
                if not success:
                    return False, error
            return True, "Match"
        
        elif isinstance(expected, list):
            if len(expected) != len(actual):
                return False, f"List length mismatch at {path}: expected {len(expected)}, got {len(actual)}"
            for i, (exp_item, act_item) in enumerate(zip(expected, actual)):
                success, error = self._deep_compare(exp_item, act_item, tolerance, f"{path}[{i}]")
                if not success:
                    return False, error
            return True, "Match"
        
        elif isinstance(expected, (int, float)):
            if isinstance(actual, (int, float)):
                if abs(expected - actual) <= tolerance:
                    return True, "Match"
                else:
                    return False, f"Numeric mismatch at {path}: expected {expected}, got {actual}"
            else:
                return False, f"Type mismatch at {path}: expected numeric, got {type(actual)}"
        
        elif isinstance(expected, str):
            if expected == actual:
                return True, "Match"
            # Special handling for timestamp comparisons
            elif expected == "CURRENT_TIMESTAMP" and self._is_recent_timestamp(actual):
                return True, "Match (recent timestamp)"
            elif actual == "CURRENT_TIMESTAMP" and self._is_recent_timestamp(expected):
                return True, "Match (recent timestamp)"
            # Handle future timestamp placeholders (for ETAs)
            elif expected.startswith("CURRENT_TIMESTAMP_PLUS_") and self._is_reasonable_future_timestamp(actual):
                return True, "Match (reasonable future timestamp)"
            elif actual.startswith("CURRENT_TIMESTAMP_PLUS_") and self._is_reasonable_future_timestamp(expected):
                return True, "Match (reasonable future timestamp)"
            # Handle past timestamp placeholders (for historical data)
            elif expected.startswith("CURRENT_TIMESTAMP_MINUS_") and self._is_reasonable_past_timestamp(actual):
                return True, "Match (reasonable past timestamp)"
            elif actual.startswith("CURRENT_TIMESTAMP_MINUS_") and self._is_reasonable_past_timestamp(expected):
                return True, "Match (reasonable past timestamp)"
            # Check if both are timestamps and within acceptable range
            elif self._is_timestamp(expected) and self._is_timestamp(actual):
                if self._timestamps_within_range(expected, actual, minutes=10):
                    return True, "Match (timestamps within 10 minutes)"
                else:
                    return False, f"Timestamp mismatch at {path}: expected '{expected}', got '{actual}' (difference > 10 minutes)"
            else:
                return False, f"String mismatch at {path}: expected '{expected}', got '{actual}'"
        
        elif isinstance(expected, bool):
            if expected == actual:
                return True, "Match"
            else:
                return False, f"Boolean mismatch at {path}: expected {expected}, got {actual}"
        
        else:
            if expected == actual:
                return True, "Match"
            else:
                return False, f"Value mismatch at {path}: expected {expected}, got {actual}"
    
    async def test_single_testcase(self, testcase: Dict[str, Any]) -> List[TestResult]:
        """Test all tool calls in a single testcase."""
        results = []
        test_case_id = testcase.get("test_case_id", "Unknown")
        
        # Store testcase metadata
        self.testcase_metadata[test_case_id] = {
            "user_prompt": testcase.get("user_prompt", ""),
            "metadata": testcase.get("metadata", {}),
            "intent": testcase.get("intent", ""),
            "expected_high_level_answer": testcase.get("expected_high_level_answer", ""),
            "has_golden_path": testcase.get("has_golden_path", False)
        }
        
        print(f"\nTesting {test_case_id}: {testcase.get('user_prompt', 'No prompt')[:100]}...")
        
        # Get tool interactions (new format)
        tool_interactions = testcase.get("tool_interactions", [])
        execution_flow = testcase.get("execution_flow", {})
        detailed_steps = execution_flow.get("detailed_steps", [])
        
        # NEW: Extract from execution_flow.tools_sequence (current format)
        tools_sequence = execution_flow.get("tools_sequence", [])
        expected_inputs = execution_flow.get("expected_inputs", [])
        expected_outputs = execution_flow.get("expected_outputs", [])
        
        # Collect all tool calls from all sources
        all_tool_calls = []
        
        # From execution_flow.tools_sequence (current format)
        if tools_sequence:
            for i, tool_name in enumerate(tools_sequence):
                if tool_name:  # Skip empty tool names
                    parameters = expected_inputs[i] if i < len(expected_inputs) else {}
                    expected_response = expected_outputs[i] if i < len(expected_outputs) else {}
                    all_tool_calls.append({
                        "tool": tool_name,
                        "parameters": parameters,
                        "expected_response": expected_response
                    })
        
        # From tool_interactions (new format is a list)
        if isinstance(tool_interactions, list):
            for interaction in tool_interactions:
                all_tool_calls.append({
                    "tool": interaction.get("tool"),
                    "parameters": interaction.get("parameters", {}),
                    "expected_response": interaction.get("response", {})
                })
        # Handle old format for backward compatibility
        elif isinstance(tool_interactions, dict):
            calls = tool_interactions.get("calls", [])
            expected_responses = tool_interactions.get("responses", [])
            
            for i, call in enumerate(calls):
                expected_response = expected_responses[i] if i < len(expected_responses) else {}
                all_tool_calls.append({
                    "tool": call.get("tool"),
                    "parameters": call.get("parameters", {}),
                    "expected_response": expected_response.get("response", {}) if "response" in expected_response else expected_response
                })
        
        # From execution_flow.detailed_steps (new format)
        for step in detailed_steps:
            # Handle new format where tool_call is directly in step
            if 'tool_call' in step and step['tool_call'] and step['tool_call'].get('tool'):
                tool_call_info = step['tool_call']
                all_tool_calls.append({
                    "tool": tool_call_info.get("tool"),
                    "parameters": tool_call_info.get("parameters", {}),
                    "expected_response": tool_call_info.get("response", {})
                })
            
            # Handle old format for backward compatibility
            elif 'tool_calls' in step:
                step_tool_calls = step.get("tool_calls", [])
                for tool_call_data in step_tool_calls:
                    call_info = tool_call_data.get("call", {})
                    if call_info.get("tool"):
                        all_tool_calls.append({
                            "tool": call_info.get("tool"),
                            "parameters": call_info.get("parameters", {}),
                            "expected_response": tool_call_data.get("response", {})
                        })
        
        if not all_tool_calls:
            results.append(TestResult(test_case_id, "No tools", False, "No tool calls found in testcase"))
            return results
        
        # Test each tool call
        for tool_call in all_tool_calls:
            tool_name = tool_call["tool"]
            parameters = tool_call["parameters"]
            expected_response = tool_call["expected_response"]
            
            # Skip tools not matching filter
            if self.target_tool and tool_name != self.target_tool:
                continue
            
            print(f"  Testing tool: {tool_name}")
            
            # Execute the tool call
            success, actual_response, error = await self.execute_tool_call(tool_name, parameters)
            
            if not success:
                results.append(TestResult(test_case_id, tool_name, False, error))
                continue
            
            # Compare responses
            if expected_response:
                comparison_success, comparison_error = self.compare_responses(expected_response, actual_response)
                if comparison_success:
                    results.append(TestResult(test_case_id, tool_name, True, details="Response matches expected"))
                else:
                    results.append(TestResult(test_case_id, tool_name, False, 
                                           f"Response mismatch: {comparison_error}", 
                                           f"Expected: {json.dumps(expected_response, indent=2)}\nActual: {json.dumps(actual_response, indent=2)}"))
            else:
                # If no expected response, just check that tool executed successfully
                results.append(TestResult(test_case_id, tool_name, True, details="Tool executed successfully (no expected response to compare)"))
        
        return results
    
    async def run_all_tests(self):
        """Run tests for all testcase files."""
        print("Manufacturing MCP Test Suite")
        print("=" * 50)
        print(f"Available tools: {len(self.tool_functions)}")
        if self.target_tool:
            print(f"Testing only tool: {self.target_tool}")
        else:
            print(f"Tools: {', '.join(sorted(self.tool_functions.keys()))}")
        
        testcase_files = self.get_all_testcase_files()
        print(f"\nFound {len(testcase_files)} testcase files")
        
        for testcase_file in testcase_files:
            try:
                testcase = self.load_testcase(testcase_file)
                if not testcase:
                    self.results.append(TestResult(f"TC-{testcase_file.parent.name}", "Load", False, "Failed to load testcase file"))
                    continue
                
                test_results = await self.test_single_testcase(testcase)
                self.results.extend(test_results)
                
            except Exception as e:
                error_msg = f"Error processing testcase file {testcase_file}: {str(e)}"
                print(f"ERROR: {error_msg}")
                self.results.append(TestResult(f"TC-{testcase_file.parent.name}", "Process", False, error_msg))
    
    def generate_json_report(self, filename: str = "test_results.json"):
        """Generate a detailed JSON report of test results."""
        print(f"\nGenerating JSON report: {filename}")
        
        # Group results by test case
        testcase_results = {}
        for result in self.results:
            if result.test_case_id not in testcase_results:
                testcase_results[result.test_case_id] = []
            testcase_results[result.test_case_id].append(result)
        
        # Calculate overall statistics
        total_tests = len(self.results)
        successful_tests = sum(1 for result in self.results if result.success)
        success_percentage = (successful_tests / total_tests * 100) if total_tests > 0 else 0
        
        # Build JSON report structure
        report = {
            "test_run_summary": {
                "timestamp": datetime.now().isoformat(),
                "total_test_cases": len(testcase_results),
                "total_tool_calls": total_tests,
                "successful_tool_calls": successful_tests,
                "failed_tool_calls": total_tests - successful_tests,
                "overall_success_rate": round(success_percentage, 2)
            },
            "available_tools": sorted(list(self.tool_functions.keys())),
            "test_cases": {}
        }
        
        # Add detailed results for each test case
        for test_case_id in sorted(testcase_results.keys()):
            results = testcase_results[test_case_id]
            passed_tools = [r for r in results if r.success]
            failed_tools = [r for r in results if not r.success]
            
            testcase_data = {
                "metadata": self.testcase_metadata.get(test_case_id, {}),
                "summary": {
                    "total_tools": len(results),
                    "passed_tools": len(passed_tools),
                    "failed_tools": len(failed_tools),
                    "success_rate": round((len(passed_tools) / len(results) * 100), 2) if results else 0,
                    "overall_status": "PASS" if len(failed_tools) == 0 else "FAIL"
                },
                "tool_results": {}
            }
            
            # Add individual tool results
            for result in results:
                tool_data = {
                    "status": "PASS" if result.success else "FAIL",
                    "error": result.error if not result.success else None,
                    "details": result.details
                }
                
                # Handle multiple calls to the same tool by creating a list
                if result.tool_name in testcase_data["tool_results"]:
                    # Convert to list if it's not already
                    if not isinstance(testcase_data["tool_results"][result.tool_name], list):
                        testcase_data["tool_results"][result.tool_name] = [testcase_data["tool_results"][result.tool_name]]
                    testcase_data["tool_results"][result.tool_name].append(tool_data)
                else:
                    testcase_data["tool_results"][result.tool_name] = tool_data
            
            report["test_cases"][test_case_id] = testcase_data
        
        # Add tool usage statistics
        tool_usage = {}
        tool_success_count = {}
        for result in self.results:
            tool_name = result.tool_name
            if tool_name not in tool_usage:
                tool_usage[tool_name] = 0
                tool_success_count[tool_name] = 0
            tool_usage[tool_name] += 1
            if result.success:
                tool_success_count[tool_name] += 1
        
        tool_statistics = {}
        for tool_name, total_calls in tool_usage.items():
            success_calls = tool_success_count[tool_name]
            tool_statistics[tool_name] = {
                "total_calls": total_calls,
                "successful_calls": success_calls,
                "failed_calls": total_calls - success_calls,
                "success_rate": round((success_calls / total_calls * 100), 2) if total_calls > 0 else 0
            }
        
        report["tool_statistics"] = tool_statistics
        
        # Write to file
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            print(f"JSON report saved to: {filename}")
            return filename
        except Exception as e:
            print(f"Error saving JSON report: {e}")
            return None
    
    def generate_report(self):
        """Generate a comprehensive test report."""
        total_tests = len(self.results)
        successful_tests = sum(1 for result in self.results if result.success)
        success_percentage = (successful_tests / total_tests * 100) if total_tests > 0 else 0
        
        print("\n" + "=" * 80)
        print("TEST RESULTS SUMMARY")
        print("=" * 80)
        print(f"Total Tests: {total_tests}")
        print(f"Successful: {successful_tests}")
        print(f"Failed: {total_tests - successful_tests}")
        print(f"Success Rate: {success_percentage:.2f}%")
        
        # Group results by test case
        testcase_results = {}
        for result in self.results:
            if result.test_case_id not in testcase_results:
                testcase_results[result.test_case_id] = []
            testcase_results[result.test_case_id].append(result)
        
        # Print detailed results
        print("\nDETAILED RESULTS:")
        print("-" * 80)
        
        for test_case_id in sorted(testcase_results.keys()):
            results = testcase_results[test_case_id]
            passed = sum(1 for r in results if r.success)
            total = len(results)
            
            status = "✓ PASS" if passed == total else "✗ FAIL"
            print(f"{test_case_id}: {status} ({passed}/{total} tools passed)")
            
            for result in results:
                status_icon = "✓" if result.success else "✗"
                print(f"  {status_icon} {result.tool_name}")
                if not result.success and result.error:
                    print(f"    Error: {result.error}")
                if result.details:
                    print(f"    Details: {result.details}")
        
        # Print failed tests summary
        failed_results = [r for r in self.results if not r.success]
        if failed_results:
            print(f"\nFAILED TESTS SUMMARY ({len(failed_results)} failures):")
            print("-" * 80)
            for result in failed_results:
                print(f"{result.test_case_id} - {result.tool_name}: {result.error}")
        
        print(f"\nFINAL SUCCESS RATE: {success_percentage:.2f}%")
        return success_percentage

async def main():
    """Main test runner."""
    parser = argparse.ArgumentParser(description='Manufacturing MCP Test Suite')
    parser.add_argument('--tool', type=str, help='Test only the specified tool (e.g., manage_sap_production)')
    parser.add_argument('--seed', type=int, help='Random seed for reproducible testcase shuffling (default: random)')
    
    args = parser.parse_args()
    
    # Set random seed if provided for reproducible shuffling
    if args.seed is not None:
        random.seed(args.seed)
        print(f"Using random seed: {args.seed}")
    else:
        seed = random.randint(1, 1000000)
        random.seed(seed)
        print(f"Using random seed: {seed} (use --seed {seed} to reproduce this run)")
    
    # Validate tool name if specified
    if args.tool:
        # Create a temporary tester to get available tools
        temp_tester = ManufacturingMCPTester()
        if args.tool not in temp_tester.tool_functions:
            print(f"Error: Tool '{args.tool}' not found.")
            print(f"Available tools: {', '.join(sorted(temp_tester.tool_functions.keys()))}")
            sys.exit(1)
        print(f"Testing only tool: {args.tool}")
    
    # Process testcases first (without test results)
    process_testcases()
    
    # Run tests
    tester = ManufacturingMCPTester(target_tool=args.tool)
    await tester.run_all_tests()
    success_rate = tester.generate_report()
    
    # Generate detailed JSON report
    json_filename = tester.generate_json_report()
    
    # Now reprocess testcases with test results included
    print("\nUpdating tool definition files with test results...")
    process_testcases(test_results=tester.results)
    
    print(f"\nTest completed!")
    print(f"Console report: Displayed above")
    print(f"Detailed JSON report: {json_filename}")
    print(f"Tool definition files updated with test results in tooldef/ directory")
    
    # Exit with appropriate code
    if success_rate == 100.0:
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main()) 
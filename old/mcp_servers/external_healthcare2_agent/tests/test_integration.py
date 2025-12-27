import asyncio
import glob
import json
import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

# Load environment variables from .env file in the project root
dotenv_path = os.path.join(os.path.dirname(__file__), "..", "..", ".env")
load_dotenv(dotenv_path=dotenv_path)


def get_server_port():
    """Get server port from PORT file or use default."""
    default_port = 8080
    port_file = os.path.join(os.path.dirname(__file__), "..", "PORT")
    
    if os.path.exists(port_file):
        try:
            with open(port_file, 'r') as f:
                port_value = f.read().strip()
                if port_value.isdigit():
                    port = int(port_value)
                    if 1 <= port <= 65535:
                        return port
                print(f"Warning: Invalid port in PORT file: '{port_value}'. Using default port {default_port}")
        except Exception as e:
            print(f"Warning: Error reading PORT file: {e}. Using default port {default_port}")
    
    return default_port


# Server configuration
SERVER_PORT = get_server_port()
BASE_URL = f"http://localhost:{SERVER_PORT}"
MCP_ENDPOINT = f"{BASE_URL}/mcp-all/"
JWT_TOKEN = os.getenv("JWT_API_TOKEN")


def load_test_cases():
    """
    Load all test cases from the test_cases directory.
    Returns a list of test case dictionaries.
    """
    test_cases_dir = Path(__file__).parent.parent / "test_cases"
    # Get all TC-*.json files then filter to only digits pattern
    all_files = glob.glob(str(test_cases_dir / "TC-*.json"))
    # Only include files that match TC-{digits}.json exactly
    test_case_files = [f for f in all_files if re.match(r'.*TC-\d+\.json$', f)]

    test_cases = []
    for file_path in sorted(test_case_files):
        try:
            with open(file_path, "r") as f:
                test_case = json.load(f)
                test_cases.append(test_case)
                print(
                    f"Loaded test case: {test_case['test_case_id']} - {test_case.get('intent', 'N/A')}"
                )
        except Exception as e:
            print(f"Error loading test case {file_path}: {e}")

    return test_cases


def filter_test_cases(test_cases, specific_test_case_path=None, test_case_ids=None):
    """
    Filter test cases based on provided criteria.
    
    Args:
        test_cases: List of all loaded test cases
        specific_test_case_path: Path to a specific test case file to run
        test_case_ids: List of specific test case IDs to run (e.g., ['TC-001', 'TC-003'])
        
    Returns filtered list of test case dictionaries.
    """
    if specific_test_case_path:
        # Extract test case ID from file path
        test_case_path = Path(specific_test_case_path)
        test_case_filename = test_case_path.name
        
        # Extract TC-XXX from filename
        if test_case_filename.startswith('TC-') and test_case_filename.endswith('.json'):
            target_test_case_id = test_case_filename[:-5]  # Remove .json extension
            
            # Find matching test case
            filtered_cases = [tc for tc in test_cases if tc['test_case_id'] == target_test_case_id]
            
            if not filtered_cases:
                print(f"❌ Test case '{target_test_case_id}' not found in loaded test cases")
                print(f"   Available test cases: {[tc['test_case_id'] for tc in test_cases]}")
                return []
            
            print(f"✅ Found matching test case: {target_test_case_id}")
            return filtered_cases
        else:
            print(f"❌ Invalid test case filename format: {test_case_filename}")
            print("   Expected format: TC-XXX.json")
            return []
    
    elif test_case_ids:
        # Filter by specific test case IDs
        filtered_cases = [tc for tc in test_cases if tc['test_case_id'] in test_case_ids]
        
        missing_ids = set(test_case_ids) - {tc['test_case_id'] for tc in filtered_cases}
        if missing_ids:
            print(f"⚠️  Test case IDs not found: {list(missing_ids)}")
        
        return filtered_cases
    
    else:
        # Return all test cases
        return test_cases


async def execute_tool_interaction(session, tool_interaction):
    """
    Execute a single tool interaction and validate the response.
    """
    tool_name = tool_interaction["tool"]
    parameters = tool_interaction["parameters"]
    expected_response = tool_interaction["response"]

    print(f"  Executing {tool_name} with parameters: {parameters}")

    try:
        result = await session.call_tool(tool_name, parameters)

        # Validate that we got a response
        assert result.content is not None, f"{tool_name} result content is None"
        assert len(result.content) > 0, f"{tool_name} result content is empty"

        content = result.content[0]
        assert content.type == "text", f"{tool_name} result type is not text"

        # Get the raw response
        raw_response = content.text

        # Parse the response
        try:
            actual_response = json.loads(raw_response)
        except json.JSONDecodeError as json_error:
            print(f"    ❌ JSON Parse Error: {json_error}")
            print(f"    Raw response was: '{raw_response}'")
            print(f"    Expected response format: {json.dumps(expected_response, indent=2)}")
            raise Exception(f"Failed to parse JSON response: {json_error}")

        # Validate expected fields
        for field, expected_value in expected_response.items():
            if field not in actual_response:
                print(f"    ❌ Missing field '{field}' in response")
                print(f"    Available fields: {list(actual_response.keys())}")
                print(f"    Actual response: {json.dumps(actual_response, indent=2)}")
                print(f"    Expected response: {json.dumps(expected_response, indent=2)}")
                raise Exception(f"Expected field '{field}' not found in response")
            
            if expected_value != "exists":  # Special case for fields that should exist but value doesn't matter
                actual_value = actual_response[field]
                if actual_value != expected_value:
                    print(f"    ❌ Field mismatch for '{field}':")
                    print(f"      Expected: {expected_value} (type: {type(expected_value).__name__})")
                    print(f"      Actual: {actual_value} (type: {type(actual_value).__name__})")
                    print(f"    Full actual response: {json.dumps(actual_response, indent=2)}")
                    print(f"    Full expected response: {json.dumps(expected_response, indent=2)}")
                    raise Exception(f"Field '{field}' expected '{expected_value}', got '{actual_value}'")

        print(f"  ✅ {tool_name} executed successfully")
        return True

    except Exception as e:
        print(f"  ❌ {tool_name} failed: {e}")
        raise


async def run_test_case(session, test_case):
    """
    Run a single test case by executing all tool interactions.
    """
    test_case_id = test_case["test_case_id"]
    intent = test_case.get("intent", "N/A")
    tool_interactions = test_case.get("tool_interactions", [])

    print(f"\n🧪 Running {test_case_id}: {intent}")
    print(f"  User prompt: {test_case.get('user_prompt', 'N/A')}")
    print(f"  Expected answer: {test_case.get('expected_high_level_answer', 'N/A')}")

    if not tool_interactions:
        print(f"  ⚠️  No tool interactions defined for {test_case_id}")
        return True

    try:
        for i, tool_interaction in enumerate(tool_interactions, 1):
            print(f"  Tool interaction {i}/{len(tool_interactions)}: {tool_interaction['tool']}")
            await execute_tool_interaction(session, tool_interaction)

        print(f"  ✅ {test_case_id} completed successfully")
        return True

    except Exception as e:
        print(f"\n  ❌ {test_case_id} FAILED:")
        print(f"    Error: {e}")
        print(f"    Test Case File: {test_case_id}.json")
        print(f"    Failed on tool interaction {i}/{len(tool_interactions)}")
        if i <= len(tool_interactions):
            failed_tool = tool_interactions[i-1]
            print(f"    Failed Tool: {failed_tool['tool']}")
            print(f"    Failed Parameters: {json.dumps(failed_tool['parameters'], indent=6)}")
            print(f"    Expected Response: {json.dumps(failed_tool['response'], indent=6)}")
        raise


async def run_all_tests(specific_test_case_path=None, test_case_ids=None):
    """
    Run test cases loaded from JSON files.
    
    Args:
        specific_test_case_path: Path to a specific test case file to run
        test_case_ids: List of specific test case IDs to run
    """
    if not JWT_TOKEN:
        print("Error: JWT_API_TOKEN not found in .env file.")
        return

    headers = {
        "Authorization": f"Bearer {JWT_TOKEN}",
        "Content-Type": "application/json",
        "x-ms-client-session-id": "test-conversation-123",
    }

    print(f"Connecting to {MCP_ENDPOINT}...")

    try:
        async with streamablehttp_client(MCP_ENDPOINT, headers=headers) as (
            read_stream,
            write_stream,
            _,
        ):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                print("✅ Connected to MCP server")

                # Load all test cases first
                all_test_cases = load_test_cases()
                
                # Filter test cases based on provided arguments
                test_cases = filter_test_cases(all_test_cases, specific_test_case_path, test_case_ids)

                if not test_cases:
                    print("❌ No test cases found to run!")
                    return

                if specific_test_case_path:
                    print(f"\n📋 Running specific test case: {specific_test_case_path}")
                elif test_case_ids:
                    print(f"\n📋 Running {len(test_cases)} specific test cases: {', '.join(test_case_ids)}")
                else:
                    print(f"\n📋 Found {len(test_cases)} test cases to execute")

                passed_tests = 0
                failed_tests = 0
                failed_test_cases = []

                for test_case in test_cases:
                    try:
                        await run_test_case(session, test_case)
                        passed_tests += 1
                    except Exception as e:
                        failed_tests += 1
                        failed_test_cases.append({
                            'id': test_case['test_case_id'],
                            'intent': test_case.get('intent', 'N/A'),
                            'error': str(e)
                        })
                        # Don't print here - run_test_case already printed detailed error info

                print("\n" + "="*80)
                print("📊 TEST RESULTS SUMMARY")
                print("="*80)
                print(f"✅ Passed: {passed_tests}")
                if failed_tests > 0:
                    print(f"❌ Failed: {failed_tests}")
                print(f"📈 Total: {len(test_cases)}")
                
                if failed_tests > 0:
                    print(f"\n❌ FAILED TEST CASES:")
                    for failed_case in failed_test_cases:
                        print(f"  • {failed_case['id']}: {failed_case['intent']}")
                        print(f"    Error: {failed_case['error']}")
                    print(f"\n⚠️  {failed_tests} test(s) failed - check output above for details")
                else:
                    print("\n🎉 All tests passed successfully!")

    except Exception as e:
        print(f"\n❌ Test Suite Failed: {e}")
        raise


async def test_authentication_failure():
    """
    Test authentication failure scenarios.
    """
    print("\n🔐 Testing authentication failure scenarios...")

    # Test without authentication
    headers_no_auth = {
        "Content-Type": "application/json",
        "x-ms-client-session-id": "test-conversation-123",
    }

    try:
        async with streamablehttp_client(MCP_ENDPOINT, headers=headers_no_auth) as (
            read_stream,
            write_stream,
            _,
        ):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                print(
                    "❌ Authentication test failed: Should have rejected request without auth"
                )
                return False
    except Exception as e:
        print(f"✅ Authentication failure test passed: {e}")

    # Test with invalid token
    headers_invalid_auth = {
        "Authorization": "Bearer invalid-token",
        "Content-Type": "application/json",
        "x-ms-client-session-id": "test-conversation-123",
    }

    try:
        async with streamablehttp_client(
            MCP_ENDPOINT, headers=headers_invalid_auth
        ) as (
            read_stream,
            write_stream,
            _,
        ):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                print(
                    "❌ Invalid token test failed: Should have rejected invalid token"
                )
                return False
    except Exception as e:
        print(f"✅ Invalid token test passed: {e}")

    return True


if __name__ == "__main__":
    print("🚀 Starting teleco mock server integration test...")
    print("Note: Ensure the mock server is running before executing this script.")
    print(
        "You can run it with: `uv run teleco_mock_tools` from the external_teleco_agent directory."
    )
    print()
    print("Usage:")
    print("  python test_integration.py                               # Run all test cases")
    print("  python test_integration.py TC-001                        # Run specific test case by ID")
    print("  python test_integration.py TC-001 TC-003                 # Run multiple test cases by ID")
    print("  python test_integration.py path/to/TC-091.json           # Run specific test case by file path")
    print()

    # Parse command line arguments
    specific_test_case_path = None
    test_case_ids = []
    
    if len(sys.argv) > 1:
        # Check if first argument is a file path
        first_arg = sys.argv[1]
        if first_arg.endswith('.json'):
            specific_test_case_path = first_arg
            print(f"📄 Running specific test case file: {specific_test_case_path}")
        else:
            # Treat all arguments as test case IDs
            test_case_ids = sys.argv[1:]
            print(f"🔍 Running specific test case IDs: {', '.join(test_case_ids)}")

    async def main():
        await run_all_tests(specific_test_case_path, test_case_ids)
        
        # Only run auth tests if no specific test case is specified
        if not specific_test_case_path and not test_case_ids:
            await test_authentication_failure()

    asyncio.run(main())

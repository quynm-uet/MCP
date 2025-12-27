import argparse
import asyncio
import glob
import json
import os
import traceback
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

# Load environment variables from .env file in the project root
dotenv_path = os.path.join(os.path.dirname(__file__), "..", "..", ".env")
load_dotenv(dotenv_path=dotenv_path)

# Server configuration
BASE_URL = "http://localhost:8080"
MCP_ENDPOINT = f"{BASE_URL}/mcp/"
JWT_TOKEN = os.getenv("JWT_API_TOKEN")


def load_test_cases(specific_test_ids=None):
    """
    Load test cases from the test_cases directory.

    Args:
        specific_test_ids: Optional list of specific test case IDs to load.
                          If None, loads all test cases.

    Returns:
        A list of test case dictionaries.
    """
    test_cases_dir = Path(__file__).parent.parent / "test_cases"
    test_case_files = glob.glob(str(test_cases_dir / "TC-*.json"))

    test_cases = []
    loaded_ids = set()

    for file_path in sorted(test_case_files):
        try:
            with open(file_path, "r") as f:
                test_case = json.load(f)
                test_case_id = test_case["test_case_id"]

                # If specific test IDs are requested, only load those
                if specific_test_ids and test_case_id not in specific_test_ids:
                    continue

                test_cases.append(test_case)
                loaded_ids.add(test_case_id)
                print(
                    f"Loaded test case: {test_case_id} - {test_case.get('intent', 'N/A')}"
                )
        except Exception as e:
            print(f"Error loading test case {file_path}: {e}")

    # Check if all requested test IDs were found
    if specific_test_ids:
        missing_ids = set(specific_test_ids) - loaded_ids
        if missing_ids:
            print(
                f"⚠️  Warning: The following test case IDs were not found: {', '.join(missing_ids)}"
            )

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

        # Debug: Print the raw response content
        print(f"    Raw response content: {repr(content.text)}")

        # Check if content is empty or whitespace
        if not content.text or not content.text.strip():
            print(f"    ⚠️ Empty response content from {tool_name}")
            raise ValueError(f"{tool_name} returned empty content")

        # Parse the response
        try:
            actual_response = json.loads(content.text)
        except json.JSONDecodeError as e:
            print(f"    ❌ JSON parsing failed for {tool_name}: {e}")
            print(f"    Raw content: {repr(content.text)}")
            raise

        # Validate expected fields
        for field, expected_value in expected_response.items():
            assert field in actual_response, (
                f"Expected field '{field}' not found in response"
            )
            if (
                expected_value != "exists"
            ):  # Special case for fields that should exist but value doesn't matter
                # Handle case-insensitive comparison for status fields
                actual_value = actual_response[field]
                if (
                    field == "status"
                    and isinstance(expected_value, str)
                    and isinstance(actual_value, str)
                ):
                    # Case-insensitive comparison for status fields
                    if expected_value.lower() != actual_value.lower():
                        print(
                            f"    ⚠️ Case mismatch for '{field}': expected '{expected_value}', got '{actual_value}' - attempting case-insensitive match"
                        )
                        assert expected_value.lower() == actual_value.lower(), (
                            f"Field '{field}' expected '{expected_value}' (case-insensitive), got '{actual_value}'"
                        )
                else:
                    assert actual_response[field] == expected_value, (
                        f"Field '{field}' expected '{expected_value}', got '{actual_response[field]}'"
                    )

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
            print(f"  Tool interaction {i}/{len(tool_interactions)}:")
            await execute_tool_interaction(session, tool_interaction)

        print(f"  ✅ {test_case_id} completed successfully")
        return True

    except Exception as e:
        print(f"  ❌ {test_case_id} failed: {e}")
        raise


async def run_all_tests(specific_test_ids=None):
    """
    Run test cases loaded from JSON files.

    Args:
        specific_test_ids: Optional list of specific test case IDs to run.
                          If None, runs all test cases.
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

                # Load and run test cases
                test_cases = load_test_cases(specific_test_ids)

                if not test_cases:
                    if specific_test_ids:
                        print("❌ No matching test cases found!")
                    else:
                        print("❌ No test cases found!")
                    return

                if specific_test_ids:
                    print(
                        f"\n📋 Found {len(test_cases)} matching test cases to execute"
                    )
                else:
                    print(f"\n📋 Found {len(test_cases)} test cases to execute")

                passed_tests = 0
                failed_test_cases = []

                for test_case in test_cases:
                    try:
                        await run_test_case(session, test_case)
                        passed_tests += 1
                    except Exception as e:
                        failed_test_cases.append((test_case, e))
                        print(f"❌ Test case {test_case['test_case_id']} failed: {e}")

                print("\n📊 Test Results:")
                print(f"  ✅ Passed: {passed_tests}")
                print(f"  ❌ Failed: {len(failed_test_cases)}")
                print(f"  📈 Total: {len(test_cases)}")

                if len(failed_test_cases) == 0:
                    print("\n🎉 All tests passed successfully!")
                else:
                    print(f"\n⚠️  {len(failed_test_cases)} test(s) failed")
                    for failed_test_case in failed_test_cases:
                        test_case, exception = failed_test_case
                        print(
                            f"  ❌ {test_case['test_case_id']}: {test_case['intent']}"
                        )
                        print(f"     Error Type: {type(exception).__name__}")
                        print(f"     Error Message: {str(exception)}")

                        # Get the traceback for more detailed debugging
                        if (
                            hasattr(exception, "__traceback__")
                            and exception.__traceback__
                        ):
                            tb_lines = traceback.format_tb(exception.__traceback__)
                            print("     Traceback:")
                            for line in tb_lines[-3:]:  # Show last 3 traceback entries
                                print(f"       {line.strip()}")
                        print()  # Add blank line between failed tests

    except Exception as e:
        print(f"\n❌ Test Suite Failed: {e}")
        raise


def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Run integration tests for the internal healthcare agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python test_integration.py                    # Run all test cases
  python test_integration.py TC-001            # Run only TC-001
  python test_integration.py TC-001 TC-003     # Run TC-001 and TC-003
        """,
    )

    parser.add_argument(
        "test_ids",
        nargs="*",
        help="Specific test case IDs to run (e.g., TC-001 TC-003). If not provided, runs all test cases.",
    )

    return parser.parse_args()


if __name__ == "__main__":
    args = parse_arguments()

    print("🚀 Starting internal healthcare agent integration test...")
    print(
        "Note: Ensure the healthcare agent server is running before executing this script."
    )
    print(
        "You can run it with: `uv run internal_healthcare_agent` from the internal_healthcare_agent directory."
    )

    if args.test_ids:
        print(f"📌 Running specific test cases: {', '.join(args.test_ids)}")
    else:
        print("📌 Running all available test cases")

    async def main():
        await run_all_tests(args.test_ids if args.test_ids else None)

    asyncio.run(main())

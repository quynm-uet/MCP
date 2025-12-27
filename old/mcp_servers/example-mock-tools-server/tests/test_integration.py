import asyncio
import glob
import json
import os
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


def load_test_cases():
    """
    Load all test cases from the test_cases directory.
    Returns a list of test case dictionaries.
    """
    test_cases_dir = Path(__file__).parent.parent / "test_cases"
    test_case_files = glob.glob(str(test_cases_dir / "TC-*.json"))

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

        # Parse the response
        actual_response = json.loads(content.text)

        # Validate expected fields
        for field, expected_value in expected_response.items():
            assert field in actual_response, (
                f"Expected field '{field}' not found in response"
            )
            if (
                expected_value != "exists"
            ):  # Special case for fields that should exist but value doesn't matter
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


async def run_all_tests():
    """
    Run all test cases loaded from JSON files.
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

                # Load and run all test cases
                test_cases = load_test_cases()

                if not test_cases:
                    print("❌ No test cases found!")
                    return

                print(f"\n📋 Found {len(test_cases)} test cases to execute")

                passed_tests = 0
                failed_tests = 0

                for test_case in test_cases:
                    try:
                        await run_test_case(session, test_case)
                        passed_tests += 1
                    except Exception as e:
                        failed_tests += 1
                        print(f"❌ Test case {test_case['test_case_id']} failed: {e}")

                print("\n📊 Test Results:")
                print(f"  ✅ Passed: {passed_tests}")
                print(f"  ❌ Failed: {failed_tests}")
                print(f"  📈 Total: {len(test_cases)}")

                if failed_tests == 0:
                    print("\n🎉 All tests passed successfully!")
                else:
                    print(f"\n⚠️  {failed_tests} test(s) failed")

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
    print("🚀 Starting example mock server integration test...")
    print("Note: Ensure the mock server is running before executing this script.")
    print(
        "You can run it with: `uv run example_mock_tools` from the example-mock-tools-server directory."
    )

    async def main():
        await run_all_tests()
        await test_authentication_failure()

    asyncio.run(main())

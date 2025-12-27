import glob
import json
import logging
import os
from functools import wraps
from typing import Any, Dict, List, Optional

from fastapi import HTTPException

logger = logging.getLogger(__name__)


def handle_exceptions(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except ValueError as ve:
            logger.error("Value error:", exc_info=True)
            raise HTTPException(status_code=400, detail=str(ve))
        except HTTPException as he:
            logger.error("HTTP exception:", exc_info=True)
            raise he
        except Exception as e:
            logger.error("Unexpected error:", exc_info=True)
            raise HTTPException(status_code=500, detail=f"Internal Server Error: {e}")

    return wrapper


class TestCaseLoader:
    """Loads and indexes test case data from JSON files"""

    def __init__(self, test_cases_dir: str):
        self.test_cases_dir = test_cases_dir
        self.test_cases: Dict[str, Dict] = {}
        self.tool_responses: Dict[str, List[Dict]] = {}
        self._load_test_cases()

    def _load_test_cases(self):
        """Load all TC-*.json files from the test cases directory"""
        pattern = os.path.join(self.test_cases_dir, "TC-*.json")
        json_files = glob.glob(pattern)

        logger.info(
            f"Loading test cases from {len(json_files)} files in {self.test_cases_dir}"
        )

        for file_path in json_files:
            try:
                with open(file_path, "r") as f:
                    test_case = json.load(f)
                    test_case_id = test_case.get("test_case_id")

                    if test_case_id:
                        self.test_cases[test_case_id] = test_case
                        self._index_tool_responses(test_case)

            except Exception as e:
                logger.error(f"Error loading test case from {file_path}: {e}")

        logger.info(
            f"Loaded {len(self.test_cases)} test cases with {len(self.tool_responses)} tool types"
        )

    def _index_tool_responses(self, test_case: Dict):
        """Index tool responses by tool name for quick lookup"""
        tool_interactions = test_case.get("tool_interactions", [])

        # Handle both array format (new) and object format (old)
        if isinstance(tool_interactions, list):
            # New format: tool_interactions is an array of objects
            for interaction in tool_interactions:
                tool_name = interaction.get("tool")
                parameters = interaction.get("parameters", {})
                response = interaction.get("response", {})

                if tool_name:
                    if tool_name not in self.tool_responses:
                        self.tool_responses[tool_name] = []

                    self.tool_responses[tool_name].append(
                        {
                            "parameters": parameters,
                            "response": response,
                            "test_case_id": test_case.get("test_case_id"),
                        }
                    )
        else:
            # Old format: tool_interactions is an object with calls and responses
            calls = tool_interactions.get("calls", [])
            responses = tool_interactions.get("responses", [])

            # Pair each call with its corresponding response
            for i, call in enumerate(calls):
                tool_name = call.get("tool")
                parameters = call.get("parameters", {})

                if tool_name and i < len(responses):
                    if tool_name not in self.tool_responses:
                        self.tool_responses[tool_name] = []

                    self.tool_responses[tool_name].append(
                        {
                            "parameters": parameters,
                            "response": responses[i],
                            "test_case_id": test_case.get("test_case_id"),
                        }
                    )

    def get_all_tool_names(self) -> List[str]:
        """Get all unique tool names found in test cases"""
        return list(self.tool_responses.keys())

    def get_tool_responses(self, tool_name: str) -> List[Dict]:
        """Get all responses for a specific tool"""
        return self.tool_responses.get(tool_name, [])


class TestCaseResponseProvider:
    """Provides responses based on test case data"""

    def __init__(self, test_case_loader: TestCaseLoader):
        self.loader = test_case_loader

    def get_response(
        self, tool_name: str, parameters: Dict[str, Any]
    ) -> Optional[Dict]:
        """
        Get the expected response for a tool call based on test case data.
        Matches parameters to find the most appropriate response.
        """
        tool_responses = self.loader.get_tool_responses(tool_name)

        if not tool_responses:
            logger.error(f"No test case responses found for tool: {tool_name}")
            raise ValueError(f"No test case responses found for tool: {tool_name}")

        # Try to find exact parameter match first
        for response_data in tool_responses:
            test_params = response_data["parameters"]
            if self._parameters_match(parameters, test_params):
                logger.info(
                    f"Found exact match for {tool_name} in test case {response_data['test_case_id']}"
                )
                return response_data["response"]

        # If no exact match, raise an error
        logger.error(
            f"No matching parameters found for tool {tool_name} with parameters: {parameters}"
        )
        raise ValueError(
            f"No test case response found for tool '{tool_name}' with the provided parameters"
        )

    def _parameters_match(self, actual_params: Dict, test_params: Dict) -> bool:
        """
        Check if actual parameters match test case parameters.
        Handles None values and partial matches.
        Performs case-insensitive comparison for string values and arrays of strings.
        """
        for key, test_value in test_params.items():
            actual_value = actual_params.get(key)

            # Handle None values in test cases
            if test_value is None and actual_value is None:
                continue
            elif test_value is None and actual_value is not None:
                continue
            elif key == "description":
                continue
            elif key == "severity":  # tolerate agent's severity judging
                continue
            elif key == "diagnosis":
                continue
            elif key == "include_clinical":
                continue
            elif key == "include_history":
                continue
            elif key == "frequency":  # tolerate agent's frequency judging
                continue
            elif (
                key == "metrics"
                and isinstance(test_value, list)
                and isinstance(actual_value, list)
            ):
                # Check if arrays have any intersection
                test_set = {
                    item.lower() if isinstance(item, str) else item
                    for item in test_value
                }
                actual_set = {
                    item.lower() if isinstance(item, str) else item
                    for item in actual_value
                }
                if not test_set.intersection(actual_set):
                    return False
            elif test_value is not None and actual_value is None:
                return False
            elif isinstance(test_value, str) and isinstance(actual_value, str):
                # Case-insensitive comparison for strings
                if test_value.lower() != actual_value.lower():
                    return False
            elif isinstance(test_value, list) and isinstance(actual_value, list):
                # Handle arrays - check if they have the same length first
                if len(test_value) != len(actual_value):
                    return False
                # Case-insensitive comparison for arrays of strings
                for test_item, actual_item in zip(test_value, actual_value):
                    if isinstance(test_item, str) and isinstance(actual_item, str):
                        if test_item.lower() != actual_item.lower():
                            return False
                    elif test_item != actual_item:
                        return False
            elif actual_value != test_value:
                return False

        return True

    def has_tool(self, tool_name: str) -> bool:
        """Check if a tool has test case data available"""
        return tool_name in self.loader.tool_responses

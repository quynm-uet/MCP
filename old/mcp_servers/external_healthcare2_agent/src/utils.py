import glob
import json
import logging
import os
import re
from dataclasses import dataclass
from functools import wraps
from typing import Any, Dict, List, Optional, Callable

from fastapi import HTTPException

logger = logging.getLogger(__name__)


@dataclass
class ResponseData:
    """Data class representing a test case response with parameters and response"""
    parameters: Dict[str, Any]
    response: Dict[str, Any]
    test_case_id: str


def fuzzy_address_match(address1: str, address2: str) -> float:
    """
    Fuzzy matching for addresses based on word overlap.
    
    Args:
        address1: First address to compare
        address2: Second address to compare
    
    Returns:
        Quality score from 0.0 to 1.0, where 1.0 is perfect match
        
    Examples:
        fuzzy_address_match("123 Industrial Way, Boston, MA", 
                          "ACME Manufacturing, 123 Industrial Way, Boston, MA") -> 1.0
        fuzzy_address_match("123 Main St", "456 Oak Ave") -> 0.0
        fuzzy_address_match("123 Main St", "123 Main Street") -> 0.75
    """
    if not address1 or not address2:
        return 1.0 if address1 == address2 else 0.0
    
    # Check for exact match first
    if address1.lower().strip() == address2.lower().strip():
        return 1.0
    
    def normalize_address(address: str) -> set:
        """Normalize address into a set of meaningful words"""
        # Convert to lowercase and remove punctuation
        normalized = re.sub(r'[^\w\s]', ' ', address.lower())
        # Split into words and filter out short/common words
        words = normalized.split()
        # Filter out common address stop words and short words
        stop_words = {'and', 'the', 'of', 'at', 'in', 'on', 'st', 'ave', 'rd', 'blvd', 'dr', 'ln', 'way'}
        meaningful_words = {word for word in words if len(word) > 2 and word not in stop_words}
        return meaningful_words
    
    words1 = normalize_address(address1)
    words2 = normalize_address(address2)
    
    if not words1 and not words2:
        return 1.0
    if not words1 or not words2:
        return 0.0
    
    # Calculate overlap ratio based on the smaller set
    # This ensures that a short address can match a longer one if all its words are present
    intersection = words1.intersection(words2)
    smaller_set_size = min(len(words1), len(words2))
    overlap_ratio = len(intersection) / smaller_set_size if smaller_set_size > 0 else 0.0
    
    return overlap_ratio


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
        all_files = glob.glob(pattern)
        # Only include files that match TC-{digits}.json exactly
        json_files = [f for f in all_files if re.match(r'.*TC-\d+\.json$', f)]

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
                    else:
                        logger.warning(f"Test case file {file_path} has no test_case_id")

            except Exception as e:
                logger.error(f"Error loading test case from {file_path}: {e}")

        logger.info(
            f"Loaded {len(self.test_cases)} test cases with {len(self.tool_responses)} tool types"
        )

    def _index_tool_responses(self, test_case: Dict):
        """Index tool responses by tool name for quick lookup"""
        test_case_id = test_case.get("test_case_id")
        tool_interactions = test_case.get("tool_interactions", [])

        # Handle both array format (new) and object format (old)
        if isinstance(tool_interactions, list):
            # New format: tool_interactions is an array of objects
            for i, interaction in enumerate(tool_interactions):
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
                    logger.warning(f"Test case {test_case_id}: Tool interaction {i+1} has no tool name")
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

    def __init__(self, test_case_loader: TestCaseLoader, response_provider_map: Optional[Dict[str, Callable]] = None):
        self.loader = test_case_loader
        self.response_provider_map = response_provider_map or {}

    def get_response(
        self, tool_name: str, parameters: Dict[str, Any]
    ) -> Optional[Dict]:
        """
        Get the expected response for a tool call based on test case data.
        Uses tool-specific response provider if available, otherwise uses default provider.
        """
        tool_responses_raw = self.loader.get_tool_responses(tool_name)

        if not tool_responses_raw:
            logger.error(f"No test case responses found for tool: {tool_name}")
            raise ValueError(f"No test case responses found for tool: {tool_name}")

        # Convert raw responses to ResponseData objects
        tool_responses = [
            ResponseData(
                parameters=resp["parameters"],
                response=resp["response"],
                test_case_id=resp["test_case_id"]
            )
            for resp in tool_responses_raw
        ]

        # Select response provider
        response_provider = self.response_provider_map.get(tool_name, self._default_response_provider)
        
        # Get response using the selected provider
        response = response_provider(parameters, tool_responses)
        
        if response is not None:
            return response
        
        # If no response found, raise an error
        logger.error(
            f"No matching response found for tool {tool_name} with parameters: {parameters}"
        )
        raise ValueError(
            f"No test case response found for tool '{tool_name}' with the provided parameters"
        )

    def _default_response_provider(self, parameters: Dict[str, Any], tool_responses: List[ResponseData]) -> Optional[Dict]:
        """
        Default response provider that uses exact parameter matching.
        """
        for response_data in tool_responses:
            if self._default_parameter_matcher(parameters, response_data.parameters):
                logger.info(
                    f"Found parameter match in test case {response_data.test_case_id}"
                )
                return response_data.response
        return None

    def _default_parameter_matcher(self, actual_params: Dict, test_params: Dict) -> bool:
        """
        Default parameter matcher that performs exact matching.
        Handles None values and partial matches.
        """
        for key, test_value in test_params.items():
            actual_value = actual_params.get(key)

            # Handle None values in test cases
            if test_value is None and actual_value is None:
                continue
            elif test_value is None and actual_value is not None:
                continue
            elif test_value is not None and actual_value is None:
                return False
            elif actual_value != test_value:
                return False

        return True

    def has_tool(self, tool_name: str) -> bool:
        """Check if a tool has test case data available"""
        return tool_name in self.loader.tool_responses

import glob
import json
import logging
import os
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class TestCaseLoader:
    def __init__(self, test_cases_dir: str):
        self.test_cases_dir = test_cases_dir
        self.test_cases: Dict[str, Dict] = {}
        self.tool_responses: Dict[str, List[Dict]] = {}
        self._load_test_cases()

    def _load_test_cases(self):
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
        tool_interactions = test_case.get("tool_interactions", [])
        if isinstance(tool_interactions, list):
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
            calls = tool_interactions.get("calls", [])
            responses = tool_interactions.get("responses", [])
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
        return list(self.tool_responses.keys())

    def get_tool_responses(self, tool_name: str) -> List[Dict]:
        return self.tool_responses.get(tool_name, [])


class TestCaseResponseProvider:
    def __init__(self, test_case_loader: TestCaseLoader):
        self.loader = test_case_loader

    def get_response(self, tool_name: str, parameters: Dict[str, Any]) -> Optional[Dict]:
        tool_responses = self.loader.get_tool_responses(tool_name)
        if not tool_responses:
            logger.error(f"No test case responses found for tool: {tool_name}")
            raise ValueError(f"No test case responses found for tool: {tool_name}")
        for response_data in tool_responses:
            test_params = response_data["parameters"]
            if self._parameters_match(parameters, test_params):
                logger.info(
                    f"Found exact match for {tool_name} in test case {response_data['test_case_id']}"
                )
                return response_data["response"]
        logger.error(
            f"No matching parameters found for tool {tool_name} with parameters: {parameters}"
        )
        raise ValueError(
            f"No test case response found for tool '{tool_name}' with the provided parameters"
        )

    def _parameters_match(self, actual_params: Dict, test_params: Dict) -> bool:
        for key, test_value in test_params.items():
            actual_value = actual_params.get(key)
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
        return tool_name in self.loader.tool_responses



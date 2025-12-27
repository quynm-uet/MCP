import glob
import json
import logging
import os
from functools import wraps
from typing import Any, Callable

from fastapi import HTTPException
from pydantic import BaseModel

logger = logging.getLogger(__name__)


class ResponseData(BaseModel):
    parameters: dict[str, Any]
    response: dict[str, Any]
    test_case_id: str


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
    def __init__(self, test_cases_dir: str):
        self.test_cases_dir = test_cases_dir
        self.test_cases: dict[str, dict] = {}
        self.tool_responses: dict[str, list[dict]] = {}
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
                    else:
                        logger.warning(
                            f"Test case file {file_path} has no test_case_id"
                        )

            except Exception as e:
                logger.error(f"Error loading test case from {file_path}: {e}")

        logger.info(
            f"Loaded {len(self.test_cases)} test cases with {len(self.tool_responses)} tool types"
        )

    def _index_tool_responses(self, test_case: dict):
        test_case_id = test_case.get("test_case_id")
        tool_interactions = test_case.get("tool_interactions", [])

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
                logger.warning(
                    f"Test case {test_case_id}: Tool interaction {i + 1} has no tool name"
                )

    def get_all_tool_names(self) -> list[str]:
        return list(self.tool_responses.keys())

    def get_tool_responses(self, tool_name: str) -> list[dict]:
        return self.tool_responses.get(tool_name, [])


class TestCaseResponseProvider:
    def __init__(
        self,
        test_case_loader: TestCaseLoader,
        response_provider_map: dict[str, Callable] | None = None,
    ):
        self.loader = test_case_loader
        self.response_provider_map = response_provider_map or {}

    def get_response(self, tool_name: str, parameters: dict[str, Any]) -> dict | None:
        tool_responses_raw = self.loader.get_tool_responses(tool_name)

        if not tool_responses_raw:
            logger.error(f"No test case responses found for tool: {tool_name}")
            raise ValueError(f"No test case responses found for tool: {tool_name}")

        tool_responses = [
            ResponseData(
                parameters=resp["parameters"],
                response=resp["response"],
                test_case_id=resp["test_case_id"],
            )
            for resp in tool_responses_raw
        ]

        response_provider = self.response_provider_map.get(
            tool_name, self._default_response_provider
        )

        response = response_provider(parameters, tool_responses)

        if response is not None:
            return response

        logger.error(
            f"No matching response found for tool {tool_name} with parameters: {parameters}"
        )
        raise ValueError(
            f"No test case response found for tool '{tool_name}' with the provided parameters"
        )

    def _default_response_provider(
        self, parameters: dict[str, Any], tool_responses: list[ResponseData]
    ) -> dict | None:
        for response_data in tool_responses:
            if self._default_parameter_matcher(parameters, response_data.parameters):
                logger.info(
                    f"Found parameter match in test case {response_data.test_case_id}"
                )
                return response_data.response
        return None

    def _default_parameter_matcher(
        self, actual_params: dict, test_params: dict
    ) -> bool:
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

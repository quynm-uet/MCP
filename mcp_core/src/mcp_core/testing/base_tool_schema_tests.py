"""Base pytest class for validating tool schemas across servers.

Servers should inherit and implement get_tool_map().
"""

from abc import ABC, abstractmethod
from typing import Dict, Any

from .tool_schema_tests import (
    validate_no_refs,
    validate_examples_present,
    validate_schema_structure,
    validate_examples_type,
    validate_descriptions,
    validate_regeneration,
    validate_no_error_field_in_output,
)


class BaseTestToolSchemas(ABC):
    __test__ = False  # Prevent pytest from collecting this base class directly

    @abstractmethod
    def get_tool_map(self) -> Dict[str, Any]:
        """Return a mapping of tool_name -> Tool instance for the server."""
        raise NotImplementedError

    def test_all_tools_have_no_refs(self):
        validate_no_refs(self.get_tool_map())

    def test_all_tools_have_examples_for_all_parameters(self):
        validate_examples_present(self.get_tool_map())

    def test_all_tools_have_proper_schema_structure(self):
        validate_schema_structure(self.get_tool_map())

    def test_all_tools_examples_match_parameter_types(self):
        validate_examples_type(self.get_tool_map())

    def test_all_tools_have_descriptions(self):
        validate_descriptions(self.get_tool_map())

    def test_schema_generation_consistency(self):
        validate_regeneration(self.get_tool_map())

    def test_output_models_have_no_error_field(self):
        validate_no_error_field_in_output(self.get_tool_map())

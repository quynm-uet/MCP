"""Reusable schema validation helpers for MCP tools.

Import these in server test suites and call with the server's tool map.
"""

from typing import Any, Dict


def validate_no_refs(tools: Dict[str, Any]) -> None:
    for tool_name, tool in tools.items():
        schema = tool.input_schema
        assert "$ref" not in str(schema), (
            f"Tool '{tool_name}' has $ref references in input_schema."
        )


def validate_examples_present(tools: Dict[str, Any]) -> None:
    for tool_name, tool in tools.items():
        schema = tool.input_schema
        properties = schema.get("properties", {})
        for param_name, param_schema in properties.items():
            examples = param_schema.get("examples")
            assert examples is not None, (
                f"Tool '{tool_name}', param '{param_name}' missing 'examples'"
            )
            assert len(examples) > 0, (
                f"Tool '{tool_name}', param '{param_name}' has empty 'examples'"
            )


def validate_schema_structure(tools: Dict[str, Any]) -> None:
    for tool_name, tool in tools.items():
        schema = tool.input_schema
        assert "type" in schema, f"Tool '{tool_name}' input_schema missing 'type'"
        assert schema["type"] == "object", (
            f"Tool '{tool_name}' input_schema should have type='object'"
        )
        assert "properties" in schema, (
            f"Tool '{tool_name}' input_schema missing 'properties'"
        )
        assert isinstance(schema["properties"], dict), (
            f"Tool '{tool_name}' input_schema 'properties' should be dict"
        )


def _validate_example_type(
    tool_name: str,
    param_name: str,
    param_type: str,
    example: Any,
    param_schema: Dict[str, Any],
    example_index: int,
) -> None:
    if param_type == "string":
        assert isinstance(example, str), (
            f"Tool '{tool_name}', param '{param_name}', example {example_index}: "
            f"Expected string, got {type(example).__name__}"
        )
    elif param_type == "integer":
        assert isinstance(example, int), (
            f"Tool '{tool_name}', param '{param_name}', example {example_index}: "
            f"Expected integer, got {type(example).__name__}"
        )
    elif param_type == "number":
        assert isinstance(example, (int, float)), (
            f"Tool '{tool_name}', param '{param_name}', example {example_index}: "
            f"Expected number, got {type(example).__name__}"
        )
    elif param_type == "boolean":
        assert isinstance(example, bool), (
            f"Tool '{tool_name}', param '{param_name}', example {example_index}: "
            f"Expected boolean, got {type(example).__name__}"
        )
    elif param_type == "array":
        assert isinstance(example, list), (
            f"Tool '{tool_name}', param '{param_name}', example {example_index}: "
            f"Expected array/list, got {type(example).__name__}"
        )
    elif param_type == "object":
        assert isinstance(example, dict), (
            f"Tool '{tool_name}', param '{param_name}', example {example_index}: "
            f"Expected object/dict, got {type(example).__name__}"
        )


def validate_examples_type(tools: Dict[str, Any]) -> None:
    for tool_name, tool in tools.items():
        schema = tool.input_schema
        properties = schema.get("properties", {})
        for param_name, param_schema in properties.items():
            examples = param_schema.get("examples", [])
            param_type = param_schema.get("type")
            for i, example in enumerate(examples or []):
                _validate_example_type(
                    tool_name, param_name, param_type, example, param_schema, i
                )


def validate_descriptions(tools: Dict[str, Any]) -> None:
    for tool_name, tool in tools.items():
        schema = tool.input_schema
        for param_name, param_schema in schema.get("properties", {}).items():
            description = param_schema.get("description")
            assert description is not None and isinstance(description, str) and description.strip(), (
                f"Tool '{tool_name}', param '{param_name}' missing/invalid description"
            )


def validate_regeneration(tools: Dict[str, Any]) -> None:
    for tool_name, tool in tools.items():
        regenerated_schema = tool.input_schema
        assert isinstance(regenerated_schema, dict), (
            f"Tool '{tool_name}' input_schema should return a dict"
        )


def validate_no_error_field_in_output(tools: Dict[str, Any]) -> None:
    """Validate that output models don't have an 'error' field.

    Errors should be raised using Tool.ExecutionError instead.
    """
    for tool_name, tool in tools.items():
        output_schema = tool.output_schema
        properties = output_schema.get("properties", {})
        assert "error" not in properties, (
            f"Tool '{tool_name}' output model has an 'error' field. (Value: {properties['error']}). "
            f"Errors should be raised using 'raise Tool.ExecutionError' "
            f"instead."
        )

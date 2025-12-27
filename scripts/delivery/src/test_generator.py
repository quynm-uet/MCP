"""Generate Python test files from testcase data."""

import json
from pathlib import Path
from typing import Any

import yaml

from .models import OutputCase


class LiteralBlockDumper(yaml.SafeDumper):
    """Custom YAML dumper that uses literal block style for multiline strings."""

    pass


def literal_str_representer(dumper: yaml.Dumper, data: str) -> yaml.ScalarNode:
    """Represent multiline strings using literal block style (|)."""
    if "\n" in data:
        # Use literal block style for multiline strings
        return dumper.represent_scalar("tag:yaml.org,2002:str", data, style="|")
    return dumper.represent_scalar("tag:yaml.org,2002:str", data)


# Register the custom representer for strings
LiteralBlockDumper.add_representer(str, literal_str_representer)


def generate_test_function(testcase: OutputCase, scenario: str = "sandbox_external_retail") -> str:
    """
    Generate a single test function from a testcase.

    Args:
        testcase: The testcase data
        scenario: The scenario name for init section

    Returns:
        Python function code as string
    """
    # Function name: replace - with _ in testcase_id
    func_name = f"test_case_{testcase.testcase_id.replace('-', '_')}"

    # Build the YAML docstring content
    yaml_content = {
        "query": testcase.first_user_message,
        "user_context": testcase.user_context,
        "init": {
            scenario: {
                "data_patch": testcase.data_patch,
                "golden_test_case": {
                    "tool_interactions": [
                        {"tool": ti.tool, "parameters": ti.parameters}
                        for ti in testcase.golden_path.tool_interactions
                    ]
                },
            }
        },
    }

    # Format YAML with literal blocks for multiline strings
    yaml_str = yaml.dump(
        yaml_content,
        Dumper=LiteralBlockDumper,
        default_flow_style=False,
        allow_unicode=True,
        sort_keys=False,
        width=10000,  # Very wide to avoid line wrapping within non-multiline strings
    )

    # Indent YAML for docstring (4 spaces)
    yaml_lines = yaml_str.split("\n")
    indented_yaml = "\n".join("    " + line if line.strip() else "" for line in yaml_lines)

    # Generate function
    function_code = f'''
def {func_name}(x: TestContext, judge: Judge):
    """!
{indented_yaml.rstrip()}
    """

    # Validate database hash
    validate_database(x)
'''
    return function_code


def generate_test_file(
    testcases: list[OutputCase],
    output_path: Path,
    scenario: str = "sandbox_external_retail",
) -> None:
    """
    Generate a complete Python test file from testcases.

    Args:
        testcases: List of testcases
        output_path: Path to write the Python file
        scenario: The scenario name for init section
    """
    # Generate header with imports and module docstring
    header = f'''import json

from thinkingbox.common import Judge, TestContext

"""!
scenario: {scenario}
"""


def validate_database(x: TestContext):
    result_db_hash = x.effects["{scenario}"]["result_db_hash"]
    golden_db_hash = x.effects["{scenario}"]["golden_db_hash"]

    if result_db_hash != golden_db_hash:
        diff = x.effects["{scenario}"].get("diff", [])
        error_msg = "Database hash after test execution does not match " "expected golden hash\\n"
        error_msg += f"Result hash: {{result_db_hash}}\\n"
        error_msg += f"Golden hash: {{golden_db_hash}}\\n"

        if diff:
            error_msg += f"\\nFound {{len(diff)}} difference(s):\\n"
            for i, d in enumerate(diff, 1):
                error_msg += f"\\n{{i}}. Path: {{d.get('path', 'N/A')}}\\n"
                error_msg += f"   Type: {{d.get('type', 'N/A')}}\\n"
                result_json = json.dumps(d.get("result"), ensure_ascii=False, indent=11)[0:500]
                golden_json = json.dumps(d.get("golden"), ensure_ascii=False, indent=11)[0:500]
                error_msg += f"   Result:  {{result_json}}\\n"
                error_msg += f"   Golden:  {{golden_json}}\\n"

        assert False, error_msg
'''

    # Generate all test functions
    functions = []
    for testcase in testcases:
        func_code = generate_test_function(testcase, scenario)
        functions.append(func_code)

    # Combine all parts
    content = header + "\n".join(functions)

    # Write to file
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)

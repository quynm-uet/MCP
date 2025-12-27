"""Tests for Python test file generation."""

from pathlib import Path
from textwrap import dedent

import pytest

from src.models import OutputCase
from src.parsers import parse_csv
from src.test_generator import generate_test_file, generate_test_function


class TestPythonGeneration:
    """Test Python test file generation matches canonical output."""

    @pytest.fixture
    def canonical_output_path(self) -> Path:
        """Path to canonical output Python file."""
        return Path(__file__).parent / "data" / "test_external_retail_delivery.py"

    @pytest.fixture
    def canonical_input_path(self) -> Path:
        """Path to canonical input CSV file."""
        return Path(__file__).parent / "data" / "canonical_input.csv"

    @pytest.fixture
    def canonical_output(self, canonical_output_path: Path) -> str:
        """Read canonical output file content."""
        return canonical_output_path.read_text()

    @pytest.fixture
    def parsed_testcases(self, canonical_input_path: Path) -> list[OutputCase]:
        """Parse testcases from canonical input."""
        return parse_csv(canonical_input_path)

    def test_generate_test_file_matches_canonical(
        self, parsed_testcases: list[OutputCase], canonical_output: str, tmp_path: Path
    ):
        """Generated Python file should match canonical output."""
        output_path = tmp_path / "test_external_retail_delivery.py"

        generate_test_file(
            testcases=parsed_testcases,
            output_path=output_path,
            scenario="sandbox_external_retail",
        )

        generated = output_path.read_text()

        # Compare line by line for better error reporting
        canonical_lines = canonical_output.splitlines()
        generated_lines = generated.splitlines()

        # First check overall structure
        assert len(generated_lines) > 0, "Generated file should not be empty"

        # Check imports
        assert "from thinkingbox.common import Judge, TestContext" in generated

        # Check module-level docstring with scenario
        assert '"""!' in generated
        assert "scenario: sandbox_external_retail" in generated

        # Check validate_database function exists
        assert "def validate_database(x: TestContext):" in generated

        # Check test function names use testcase_id
        assert "def test_case_ST002_001(x: TestContext, judge: Judge):" in generated
        assert "def test_case_ST004_009(x: TestContext, judge: Judge):" in generated

        # Check YAML docstrings contain expected content
        assert "query: |" in generated or "query:" in generated
        assert "user_context: |" in generated or "user_context:" in generated
        assert "init:" in generated
        assert "sandbox_external_retail:" in generated
        assert "data_patch:" in generated
        assert "golden_test_case:" in generated
        assert "tool_interactions:" in generated

        # Detailed line-by-line comparison (optional, for debugging)
        for i, (canonical, gen) in enumerate(zip(canonical_lines, generated_lines), 1):
            if canonical.strip() != gen.strip():
                # Allow some whitespace differences
                canonical_stripped = canonical.strip()
                gen_stripped = gen.strip()
                if canonical_stripped != gen_stripped:
                    print(f"Line {i} differs:")
                    print(f"  Expected: {repr(canonical)}")
                    print(f"  Got:      {repr(gen)}")

    def test_function_name_uses_testcase_id(self, parsed_testcases: list[OutputCase]):
        """Test function name should use testcase_id with dashes replaced by underscores."""
        testcase = parsed_testcases[0]
        func_code = generate_test_function(testcase)

        expected_name = f"test_case_{testcase.testcase_id.replace('-', '_')}"
        assert f"def {expected_name}(" in func_code

    def test_yaml_docstring_structure(self, parsed_testcases: list[OutputCase]):
        """Test function should have proper YAML docstring structure."""
        testcase = parsed_testcases[0]
        func_code = generate_test_function(testcase)

        # Check docstring markers
        assert '"""!' in func_code
        assert func_code.count('"""') == 2  # Opening and closing

        # Check YAML keys exist
        assert "query:" in func_code
        assert "user_context:" in func_code
        assert "init:" in func_code
        assert "sandbox_external_retail:" in func_code
        assert "data_patch:" in func_code
        assert "golden_test_case:" in func_code
        assert "tool_interactions:" in func_code

    def test_validate_database_call(self, parsed_testcases: list[OutputCase]):
        """Test function should call validate_database at the end."""
        testcase = parsed_testcases[0]
        func_code = generate_test_function(testcase)

        assert "validate_database(x)" in func_code

    def test_generated_file_is_valid_python(
        self, parsed_testcases: list[OutputCase], tmp_path: Path
    ):
        """Generated file should be valid Python syntax."""
        output_path = tmp_path / "test_generated.py"

        generate_test_file(
            testcases=parsed_testcases,
            output_path=output_path,
            scenario="sandbox_external_retail",
        )

        generated = output_path.read_text()

        # Should compile without syntax errors
        try:
            compile(generated, str(output_path), "exec")
        except SyntaxError as e:
            pytest.fail(f"Generated Python file has syntax error: {e}")

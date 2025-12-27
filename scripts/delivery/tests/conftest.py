"""Pytest fixtures for delivery pipeline tests."""

from pathlib import Path
from typing import Any

import pytest


@pytest.fixture
def sample_spreadsheet_row() -> dict[str, Any]:
    """Sample spreadsheet row matching expected format."""
    return {
        "Test Case Internal ID": "ST002-001",
        "Domain": "Returns",
        "Initial User Intention": "Hi, I want to return my laptop.",
        "User Agent Instructions": "Persona: Ash - Customer\nIntent: Return request",
        "Data Patch": '{"zendesk_users": [{"id": "101", "name": "Ash"}]}',
        "Golden Actions": 'get_order: {"order_id": "ORD-123"}\ncreate_rma: {"order_id": "ORD-123"}',
    }


@pytest.fixture
def sample_spreadsheet_row_minimal() -> dict[str, Any]:
    """Minimal spreadsheet row with only required fields."""
    return {
        "Test Case Internal ID": "ST001-001",
        "Domain": None,
        "Initial User Intention": None,
        "User Agent Instructions": None,
        "Data Patch": None,
        "Golden Actions": None,
    }


@pytest.fixture
def sample_spreadsheet_row_invalid_json() -> dict[str, Any]:
    """Spreadsheet row with invalid JSON in Data Patch."""
    return {
        "Test Case Internal ID": "ST003-001",
        "Domain": "Test",
        "Initial User Intention": "Test query",
        "User Agent Instructions": "Test context",
        "Data Patch": "invalid json {{{",
        "Golden Actions": None,
    }


@pytest.fixture
def sample_data_patch() -> dict[str, Any]:
    """Sample data patch structure."""
    return {
        "zendesk_users": [
            {
                "id": "101",
                "name": "Ash Johnson",
                "role": "end-user",
                "email": "ash@example.com",
            }
        ],
        "zendesk_tickets": [],
        "external_retail_toolset_oms_models_orders": [
            {
                "id": "ORD-123",
                "status": "delivered",
                "customer_id": "CUS-123",
            }
        ],
    }


@pytest.fixture
def sample_golden_actions() -> str:
    """Sample golden actions string."""
    return """get_order: {"order_id": "ORD-123"}
create_rma: {"order_id": "ORD-123", "reason": "not_needed"}"""


@pytest.fixture
def tmp_output_dir(tmp_path: Path) -> Path:
    """Temporary output directory for tests."""
    output_dir = tmp_path / "testcases"
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


@pytest.fixture
def sample_csv_file(tmp_path: Path) -> Path:
    """Create a sample CSV file for testing."""
    csv_content = """Test Case Internal ID,Domain,Initial User Intention,User Agent Instructions,Data Patch,Golden Actions
ST001-001,Returns,I want to return my order,Persona: Test User,"{}",get_order: {"order_id": "ORD-001"}
ST001-002,Billing,Check my bill,Persona: Test User 2,"{}",get_account: {"account_id": "ACC-001"}
"""
    csv_file = tmp_path / "test_data.csv"
    csv_file.write_text(csv_content)
    return csv_file


@pytest.fixture
def expected_testcase() -> dict[str, Any]:
    """Expected testcase output structure."""
    return {
        "testcase_id": "ST002-001",
        "first_user_message": "Hi, I want to return my laptop.",
        "user_context": "Persona: Ash - Customer\nIntent: Return request",
        "data_patch": {"zendesk_users": [{"id": "101", "name": "Ash"}]},
        "golden_path": {
            "tool_interactions": [
                {"tool": "get_order", "parameters": {"order_id": "ORD-123"}},
                {"tool": "create_rma", "parameters": {"order_id": "ORD-123"}},
            ]
        },
        "enable_user_llm": True,
    }

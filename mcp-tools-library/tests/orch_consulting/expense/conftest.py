"""Shared fixtures for expense tests."""

import pytest
import pathlib
from mcp_core.db.database import InMemoryDatabase


@pytest.fixture
def db_with_initial_data():
    """Load expense initial data."""
    base_dir = pathlib.Path(__file__).parents[3]

    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "orch_consulting"
        / "expense"
        / "initial_data"
    )

    return InMemoryDatabase(
        additional_sources={
            "expense": (
                str(data_dir),
                "mcp_tools_library.orch_consulting.expense.models"
            )
        }
    )

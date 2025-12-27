"""Shared fixtures for dataverse tests."""

import pytest
import pathlib
from mcp_core.db.database import InMemoryDatabase


@pytest.fixture
def db_with_initial_data():
    """Load dataverse initial data."""
    base_dir = pathlib.Path(__file__).parents[3]

    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "orch_corporate_bank"
        / "dataverse"
        / "initial_data"
    )

    return InMemoryDatabase(
        additional_sources={
            "dataverse": (
                str(data_dir),
                "mcp_tools_library.orch_corporate_bank.dataverse.models"
            )
        }
    )

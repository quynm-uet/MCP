"""Shared fixtures for awsdatawarehouse tests."""

import pytest
import pathlib
from mcp_core.db.database import InMemoryDatabase


@pytest.fixture
def db_with_initial_data():
    """Load awsdatawarehouse initial data."""
    base_dir = pathlib.Path(__file__).parents[3]

    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "orch_corporate_bank"
        / "awsdatawarehouse"
        / "initial_data"
    )

    return InMemoryDatabase(
        additional_sources={
            "awsdatawarehouse": (
                str(data_dir),
                "mcp_tools_library.orch_corporate_bank.awsdatawarehouse.models"
            )
        }
    )

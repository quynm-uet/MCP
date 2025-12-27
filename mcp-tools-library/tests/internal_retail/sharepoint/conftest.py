"""Fixtures for SharePoint tests in the library."""

import os

import pytest
from mcp_core import InMemoryDatabase


@pytest.fixture
async def test_db():
    """Create a test database with SharePoint test data.

    Data is loaded via additional_sources from the initial_data directory.
    """
    data_dir = os.path.join(
        os.path.dirname(__file__),
        "..",
        "..",
        "..",
        "src",
        "mcp_tools_library",
        "internal_retail",
        "sharepoint",
        "initial_data",
    )
    data_dir = os.path.abspath(data_dir)

    db = InMemoryDatabase(
        additional_sources={
            "sharepoint": (
                data_dir,
                "mcp_tools_library.internal_retail.sharepoint.models",
            )
        }
    )
    return db

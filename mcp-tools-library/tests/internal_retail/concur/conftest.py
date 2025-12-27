"""Fixtures for Concur tests in the library."""

import os

import pytest
from mcp_core import InMemoryDatabase


@pytest.fixture
def db_fixture():
    """Create a test database with Concur test data."""
    # Use the actual data directory from the library
    data_dir = os.path.join(
        os.path.dirname(__file__),
        "../../../src/mcp_tools_library/internal_retail/concur/initial_data",
    )
    # Use additional_sources pattern for namespace-based toolsets
    return InMemoryDatabase(
        data_dir=None,  # No primary data dir
        additional_sources={
            "concur": (data_dir, "mcp_tools_library.internal_retail.concur.models")
        }
    )


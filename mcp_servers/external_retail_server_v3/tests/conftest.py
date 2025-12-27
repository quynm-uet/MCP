"""Pytest configuration for external retail server tests."""

import pytest

from src.app import create_server


@pytest.fixture(scope="session", autouse=True)
def initialize_server():
    """Initialize the server to load all tools before tests run."""
    # Create server to trigger tool registry initialization
    mcp_server, _ = create_server()
    
    # Store server for other fixtures to use
    pytest.mcp_server = mcp_server
    yield


@pytest.fixture(scope="session")
def test_db_cache():
    """Provide database cache for testing data generator tools."""
    mcp_server = pytest.mcp_server
    # Get the domain registry from the server
    registry = getattr(mcp_server, "_domain_registry", None)
    if registry is None:
        raise RuntimeError("Server was not properly initialized with domain registry")
    
    # Get external_retail_v3 domain cache
    db_cache = registry.get_cache("external_retail_v3")
    if db_cache is None:
        raise RuntimeError("external_retail_v3 database cache not found")
    
    return db_cache


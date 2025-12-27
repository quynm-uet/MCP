"""Pytest configuration and fixtures for integration tests."""

import os
import sys
from pathlib import Path

import pytest
from starlette.testclient import TestClient

# Add project root to path so we can import server modules
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Add mcp_servers to path
mcp_servers_path = project_root / "mcp_servers"
sys.path.insert(0, str(mcp_servers_path))


@pytest.fixture(scope="session")
def anyio_backend():
    """Force anyio to use only asyncio backend."""
    return "asyncio"


@pytest.fixture(scope="session")
def test_client(tmp_path_factory):
    """Create a test client that handles lifespan events properly.
    
    This fixture uses TestClient which properly starts/stops the FastAPI lifespan,
    ensuring that the MCP session manager is initialized correctly.
    """
    # Set environment variable to use MLHub data patch generator in tests
    os.environ["USE_MLHUB_DATA_PATCH_GENERATOR"] = "1"
    
    # Import the server creation function
    from external_retail_server_v3.src.app import create_server
    
    # Create a dummy data generator config for tests
    tmp_dir = tmp_path_factory.mktemp("config")
    dummy_config_path = tmp_dir / "dummy_data_gen_config.yaml"
    # Config needs at least one model, even though we'll mock the function
    dummy_config_path.write_text("""# Dummy config for tests
models:
  gpt-4o:
    deployment: gpt-4o
    provider: openai
api_key: dummy_key
temperature: 0.7
""")
    
    # Create server with sandbox tools enabled and dummy config
    _, app = create_server(
        enable_sandbox_mcp_tools=True,
        data_generator_config_path=str(dummy_config_path)
    )
    
    # TestClient properly handles lifespan events which are required for MCP
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client
    
    # Clean up environment variable after tests
    os.environ.pop("USE_MLHUB_DATA_PATCH_GENERATOR", None)


class AsyncTestClientWrapper:
    """Wrapper that makes TestClient work with async/await syntax."""
    
    def __init__(self, client: TestClient):
        self._client = client
    
    async def get(self, *args, **kwargs):
        """Async wrapper for get method."""
        return self._client.get(*args, **kwargs)
    
    async def post(self, *args, **kwargs):
        """Async wrapper for post method."""
        return self._client.post(*args, **kwargs)
    
    async def put(self, *args, **kwargs):
        """Async wrapper for put method."""
        return self._client.put(*args, **kwargs)
    
    async def delete(self, *args, **kwargs):
        """Async wrapper for delete method."""
        return self._client.delete(*args, **kwargs)
    
    async def patch(self, *args, **kwargs):
        """Async wrapper for patch method."""
        return self._client.patch(*args, **kwargs)


@pytest.fixture
def async_client(test_client):
    """Provide async-compatible test client.
    
    This wraps the sync TestClient to work with async/await syntax
    while still benefiting from TestClient's lifespan handling.
    """
    return AsyncTestClientWrapper(test_client)


@pytest.fixture
def sync_client(test_client):
    """Provide test client as sync_client for compatibility."""
    return test_client


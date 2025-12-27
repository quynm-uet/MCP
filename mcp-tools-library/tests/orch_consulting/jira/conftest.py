"""Test fixtures for Jira tests."""

from pathlib import Path
import pytest

from mcp_core.db.database import InMemoryDatabase


@pytest.fixture
def db_with_initial_data():
    """Create a database with initial data loaded."""
    initial_data_dir = Path(__file__).parents[3] / "src" / "mcp_tools_library" / "orch_consulting" / "jira" / "initial_data"
    
    db = InMemoryDatabase(
        additional_sources={
            "jira": (
                str(initial_data_dir),
                "mcp_tools_library.orch_consulting.jira.models"
            )
        }
    )
    return db

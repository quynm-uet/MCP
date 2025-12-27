"""Fixtures for SharePoint tests in the library."""

import pytest

from .test_helpers import create_test_db_with_models


@pytest.fixture
def test_db():
    """Create a test database with SharePoint test data using test_helpers.
    
    Note: For orch_corporate_bank, file Content is stored as plain text,
    not base64. The base64 conversion happens at the API boundary.
    """
    return create_test_db_with_models()


@pytest.fixture
def sample_site_url():
    """Sample SharePoint site URL for testing."""
    return "https://hearthlinegoods.sharepoint.com/sites/hr-policy-library"


@pytest.fixture
def sample_folder_path():
    """Sample folder path for testing."""
    return "Shared Documents"

"""Tests for the list_folder tool."""

from datetime import datetime

import pytest

from mcp_tools_library.orch_corporate_bank.sharepoint.models import Folder, File
from mcp_tools_library.orch_corporate_bank.sharepoint.tools.list_folder import ListFolderInput, ListFolderTool
from .test_helpers import create_test_db_with_models


@pytest.fixture
def test_db():
    """Create a test database with model-based data."""
    return create_test_db_with_models()


@pytest.mark.anyio
async def test_list_folder_success_root(test_db):
    """Test successful listing of files and folders in the root folder."""
    tool = ListFolderTool()

    # Create request for the root folder (Shared Documents)
    request = ListFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        id="01FOLDER001"  # Shared Documents root
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify results - should have at least some folders and files
    assert len(result.response) >= 1

    # Count folders and files
    folders = [item for item in result.response if item.IsFolder]
    files = [item for item in result.response if not item.IsFolder]

    # At least one folder or file should exist
    assert len(folders) + len(files) >= 1


@pytest.mark.anyio
async def test_list_folder_success_subfolder(test_db):
    """Test successful listing of files and folders in a subfolder."""
    tool = ListFolderTool()

    # Create request for the Reports subfolder
    request = ListFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        id="01FOLDER002"  # Reports folder
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify results - at least one item is returned
    assert len(result.response) >= 1

    # Count folders and files
    folders = [item for item in result.response if item.IsFolder]
    files = [item for item in result.response if not item.IsFolder]

    # Only check if there are any items
    total_items = len(folders) + len(files)
    assert total_items >= 1


@pytest.mark.anyio
async def test_list_folder_empty(test_db):
    """Test listing an empty folder."""
    tool = ListFolderTool()

    # Create an empty folder for this test
    empty_folder = Folder(
        Id="01FOLDER_EMPTY",
        Name="EmptyFolder",
        DisplayName="Empty Folder",
        Path="Shared Documents/EmptyFolder",
        LastModified=datetime.now().isoformat(),
        Size=0,
        MediaType="application/vnd.ms-folder",
        IsFolder=True,
        ETag="{EMPTY-FOLDER-ETAG}",
        FileLocator=None,
        site_id="site1",
        parent_id="01FOLDER001",
    )
    test_db._store[Folder].append(empty_folder)

    # Create request for the empty folder
    request = ListFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        id="01FOLDER_EMPTY",
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify results
    assert len(result.response) == 0  # Empty folder


@pytest.mark.anyio
async def test_list_folder_not_found(test_db):
    """Test error handling when the folder does not exist."""
    tool = ListFolderTool()

    # Create request with non-existent folder
    request = ListFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        id="01NONEXISTENT"
    )

    # Expect an exception with "Folder not found" message
    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    # Verify error message
    assert "Folder not found" in str(excinfo.value)

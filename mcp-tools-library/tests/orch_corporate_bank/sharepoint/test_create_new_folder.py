"""Tests for the create_new_folder tool."""

import pytest

from mcp_tools_library.orch_corporate_bank.sharepoint.models import Site, Folder, List as SPList
from mcp_tools_library.orch_corporate_bank.sharepoint.tools.create_new_folder import (
    CreateNewFolderInput,
    CreateNewFolderOutput,
    CreateNewFolderTool,
)
from .test_helpers import create_test_db_with_models


@pytest.fixture
def test_db():
    """Create a test database with model-based data."""
    return create_test_db_with_models()


@pytest.mark.anyio
async def test_create_new_folder_success(test_db):
    """Test successful creation of a single folder."""
    tool = CreateNewFolderTool()

    # Create request for a simple folder
    request = CreateNewFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        table="Shared Documents",
        path="NewReports",
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify result is a CreateNewFolderOutput
    assert isinstance(result, CreateNewFolderOutput)

    # Verify output contains correct folder information
    assert result.Name == "NewReports"
    assert result.DisplayName == "NewReports"
    assert result.Path == "Shared Documents/NewReports"
    assert result.IsFolder is True

    # Verify folder was created
    folders = test_db.get_all(Folder)
    created_folder = next(
        (f for f in folders if f.Path == "Shared Documents/NewReports"),
        None,
    )

    assert created_folder is not None
    assert created_folder.Name == "NewReports"
    assert created_folder.DisplayName == "NewReports"
    assert created_folder.IsFolder is True
    assert created_folder.site_id == "site1"


@pytest.mark.anyio
async def test_create_nested_folder_path(test_db):
    """Test creation of a nested folder path."""
    tool = CreateNewFolderTool()

    # Create request with a multi-level path
    request = CreateNewFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        table="Shared Documents",
        path="NewLevel1/NewLevel2/NewLevel3",
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify result
    assert isinstance(result, CreateNewFolderOutput)
    assert result.Name == "NewLevel3"
    assert result.DisplayName == "NewLevel3"
    assert result.Path == "Shared Documents/NewLevel1/NewLevel2/NewLevel3"
    assert result.IsFolder is True
    assert result.MediaType == "application/vnd.ms-folder"

    # Verify all folders in the path were created
    folders = test_db.get_all(Folder)

    # First level: NewLevel1
    level1_folder = next(
        (f for f in folders if f.Path == "Shared Documents/NewLevel1"),
        None,
    )
    assert level1_folder is not None
    assert level1_folder.Name == "NewLevel1"

    # Second level: NewLevel2
    level2_folder = next(
        (f for f in folders if f.Path == "Shared Documents/NewLevel1/NewLevel2"),
        None,
    )
    assert level2_folder is not None
    assert level2_folder.Name == "NewLevel2"
    assert level2_folder.parent_id == level1_folder.Id

    # Third level: NewLevel3
    level3_folder = next(
        (f for f in folders if f.Path == "Shared Documents/NewLevel1/NewLevel2/NewLevel3"),
        None,
    )
    assert level3_folder is not None
    assert level3_folder.Name == "NewLevel3"
    assert level3_folder.parent_id == level2_folder.Id


@pytest.mark.anyio
async def test_create_existing_folder(test_db):
    """Test handling when trying to create a folder that already exists."""
    tool = CreateNewFolderTool()

    # First create a new folder
    request = CreateNewFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        table="Shared Documents",
        path="TestFolder",
    )

    # Execute tool first time
    result1 = await tool.run(test_db, request)
    assert isinstance(result1, CreateNewFolderOutput)
    assert result1.Name == "TestFolder"
    assert result1.Path == "Shared Documents/TestFolder"

    # Get the folder count after first creation
    folder_count_after_first = len(test_db.get_all(Folder))

    # Execute tool second time with same parameters
    result2 = await tool.run(test_db, request)

    # Verify result is a CreateNewFolderOutput with existing folder info
    assert isinstance(result2, CreateNewFolderOutput)
    assert result2.Name == "TestFolder"
    assert result2.Path == "Shared Documents/TestFolder"
    assert result2.IsFolder is True
    assert result2.Id == result1.Id  # Should be the same folder

    # Verify no new folder was created
    folder_count_after_second = len(test_db.get_all(Folder))
    assert folder_count_after_second == folder_count_after_first


@pytest.mark.anyio
async def test_create_folder_site_not_found(test_db):
    """Test error handling when the site does not exist."""
    tool = CreateNewFolderTool()

    # Create request with non-existent site
    request = CreateNewFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/nonexistent",
        table="Shared Documents",
        path="Reports",
    )

    # Expect an exception with "Site not found" message
    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    # Verify error message
    assert "Site not found" in str(excinfo.value)


@pytest.mark.anyio
async def test_create_folder_list_not_found(test_db):
    """Test error handling when the list does not exist."""
    tool = CreateNewFolderTool()

    # Create request with non-existent list
    request = CreateNewFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        table="NonexistentList",
        path="Reports",
    )

    # Expect an exception with "List not found" message
    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    # Verify error message
    assert "List not found" in str(excinfo.value)

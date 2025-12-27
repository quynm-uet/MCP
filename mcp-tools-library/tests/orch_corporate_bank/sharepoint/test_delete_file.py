"""Tests for the delete_file tool."""

import pytest

from mcp_tools_library.orch_corporate_bank.sharepoint.tools.delete_file import DeleteFileInput, DeleteFileOutput, DeleteFileTool
from mcp_tools_library.orch_corporate_bank.sharepoint.models import Site, Folder, File
from .test_helpers import create_test_db_with_models


@pytest.fixture
def test_db():
    """Create a test database with model-based data."""
    db = create_test_db_with_models()
    
    # Add additional files for delete tests
    extra_files = [
        File(
            Id="01FILEA1D8B6FAEC3BAD26",
            ItemId=10,
            Name="FileToDelete.docx",
            DisplayName="File To Delete",
            Path="Shared Documents/FileToDelete.docx",
            LastModified="2025-09-05T14:23:00Z",
            Size=5000,
            MediaType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            IsFolder=False,
            ETag="{ABC12345-0B16-45EA-8E9C-8A370002D9B4},1",
            FileLocator=None,
            site_id="site1",
            folder_id="01FOLDER001",
            Content="base64content",
        ),
        File(
            Id="01FILE6C990C7B63E24A23",
            ItemId=11,
            Name="OtherSiteFile.docx",
            DisplayName="Other Site File",
            Path="Shared Documents/OtherSiteFile.docx",
            LastModified="2025-09-05T14:23:00Z",
            Size=5000,
            MediaType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            IsFolder=False,
            ETag="{DEF67890-0B16-45EA-8E9C-8A370002D9B4},1",
            FileLocator=None,
            site_id="site2",  # Different site
            folder_id="01FOLDER006",
            Content="base64content",
        ),
    ]
    for f in extra_files:
        db._store[File].append(f)
    
    return db


@pytest.mark.anyio
async def test_delete_file_success(test_db):
    """Test successful deletion of a file."""
    tool = DeleteFileTool()

    # Verify file exists before deletion
    initial_files = test_db.get_all(File)
    assert any(f.Id == "01FILEA1D8B6FAEC3BAD26" for f in initial_files)

    # Create request
    request = DeleteFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        id="01FILEA1D8B6FAEC3BAD26"
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify result is a DeleteFileOutput (empty)
    assert isinstance(result, DeleteFileOutput)

    # Verify file was deleted from database
    files_after = test_db.get_all(File)
    assert not any(f.Id == "01FILEA1D8B6FAEC3BAD26" for f in files_after)

    # Verify that we have one less file
    assert len(files_after) == len(initial_files) - 1


@pytest.mark.anyio
async def test_delete_file_site_not_found(test_db):
    """Test error handling when the site does not exist."""
    tool = DeleteFileTool()

    request = DeleteFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/nonexistent",
        id="01FILEA1D8B6FAEC3BAD26"
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "Site not found" in str(excinfo.value)

    # Verify file was NOT deleted
    files = test_db.get_all(File)
    assert any(f.Id == "01FILEA1D8B6FAEC3BAD26" for f in files)


@pytest.mark.anyio
async def test_delete_file_not_found(test_db):
    """Test error handling when the file does not exist."""
    tool = DeleteFileTool()

    request = DeleteFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        id="01NONEXISTENT"
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "File with ID 01NONEXISTENT not found" in str(excinfo.value)


@pytest.mark.anyio
async def test_delete_folder_error(test_db):
    """Test error handling when trying to delete a folder."""
    tool = DeleteFileTool()

    request = DeleteFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        id="01FOLDER001",  # This is a folder ID
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    # Folders are stored separately, so trying to delete a folder ID as a file will result in "not found"
    assert "not found" in str(excinfo.value).lower()


@pytest.mark.anyio
async def test_delete_file_wrong_site(test_db):
    """Test error handling when the file belongs to a different site."""
    tool = DeleteFileTool()

    # Try to delete a file from site2 using site1's URL
    request = DeleteFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        id="01FILE6C990C7B63E24A23",  # This file belongs to site2
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "does not belong to site" in str(excinfo.value)

    # Verify file was NOT deleted
    files = test_db.get_all(File)
    assert any(f.Id == "01FILE6C990C7B63E24A23" for f in files)

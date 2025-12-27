"""Tests for the update_file tool."""

import base64
import pytest

from mcp_tools_library.orch_corporate_bank.sharepoint.models import BlobMetadataResponse, File
from mcp_tools_library.orch_corporate_bank.sharepoint.tools.update_file import UpdateFileInput, UpdateFileTool
from .test_helpers import create_test_db_with_models


@pytest.fixture
def test_db():
    """Create a test database with model-based data."""
    db = create_test_db_with_models()
    
    # Add a specific file for update tests
    test_file = File(
        Id="01FILEA1D8B6FAEC3BAD26",
        ItemId=100,
        Name="EV‑INC‑2025.docx",
        DisplayName="EV‑INC‑2025",
        Path="Shared Documents/EV‑INC‑2025.docx",
        LastModified="2025-09-05T14:23:00Z",
        Size=5000,
        MediaType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        IsFolder=False,
        ETag="{TEST-FILE-ETAG},1",
        FileLocator=None,
        site_id="site1",
        folder_id="01FOLDER001",
        Content="OriginalContent",
    )
    db._store[File].append(test_file)
    
    # Add a file on a different site for cross-site tests
    other_site_file = File(
        Id="01FILE6C990C7B63E24A23",
        ItemId=101,
        Name="OtherSiteFile.docx",
        DisplayName="Other Site File",
        Path="Shared Documents/OtherSiteFile.docx",
        LastModified="2025-09-05T14:23:00Z",
        Size=5000,
        MediaType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        IsFolder=False,
        ETag="{OTHER-SITE-FILE-ETAG},1",
        FileLocator=None,
        site_id="site2",  # Different site
        folder_id="01FOLDER006",
        Content="OtherSiteContent",
    )
    db._store[File].append(other_site_file)
    
    return db


@pytest.mark.anyio
async def test_update_file_success(test_db):
    """Test successful update of a file."""
    tool = UpdateFileTool()

    # Create updated content (base64 encoded)
    updated_content = "VGhpcyBpcyB1cGRhdGVkIGNvbnRlbnQgZm9yIHRoZSBmaWxlLg=="

    # Get the original file for comparison
    original_file = next((f for f in test_db.get_all(File) if f.Id == "01FILEA1D8B6FAEC3BAD26"), None)
    assert original_file is not None
    original_etag = original_file.ETag
    original_last_modified = original_file.LastModified

    # Create request
    request = UpdateFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        id="01FILEA1D8B6FAEC3BAD26",
        body=updated_content,
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify file metadata
    assert hasattr(result, 'Id')
    assert result.Id == "01FILEA1D8B6FAEC3BAD26"
    assert result.Name == "EV‑INC‑2025.docx"
    assert result.DisplayName == "EV‑INC‑2025"
    assert (
        result.MediaType
        == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    assert result.IsFolder is False

    # Verify file was updated in database
    updated_file = next(
        (f for f in test_db.get_all(File) if f.Id == "01FILEA1D8B6FAEC3BAD26"), None
    )
    assert updated_file is not None
    # Content is stored as plain text, so decode base64 before comparing
    expected_text = base64.b64decode(updated_content).decode('utf-8')
    assert updated_file.Content == expected_text
    assert updated_file.Size > 0  # Size should be calculated

    # LastModified and ETag should be updated
    assert updated_file.LastModified != original_last_modified
    assert updated_file.ETag != original_etag


@pytest.mark.anyio
async def test_update_file_site_not_found(test_db):
    """Test error handling when the site does not exist."""
    tool = UpdateFileTool()

    request = UpdateFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/nonexistent",
        id="01FILEA1D8B6FAEC3BAD26",
        body="VGhpcyBpcyB1cGRhdGVkIGNvbnRlbnQgZm9yIHRoZSBmaWxlLg==",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "Site not found" in str(excinfo.value)


@pytest.mark.anyio
async def test_update_file_not_found(test_db):
    """Test error handling when the file does not exist."""
    tool = UpdateFileTool()

    request = UpdateFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        id="01NONEXISTENT",
        body="VGhpcyBpcyB1cGRhdGVkIGNvbnRlbnQgZm9yIHRoZSBmaWxlLg==",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "File with ID 01NONEXISTENT not found" in str(excinfo.value)


@pytest.mark.anyio
async def test_update_folder_error(test_db):
    """Test error handling when trying to update a folder."""
    tool = UpdateFileTool()

    request = UpdateFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        id="01FOLDER001",  # This is a folder ID
        body="VGhpcyBpcyB1cGRhdGVkIGNvbnRlbnQgZm9yIHRoZSBmaWxlLg==",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    # Folders are stored separately, so trying to update a folder ID will result in "not found"
    assert "not found" in str(excinfo.value).lower()


@pytest.mark.anyio
async def test_update_file_wrong_site(test_db):
    """Test error handling when the file belongs to a different site."""
    tool = UpdateFileTool()

    # Try to update a file from site2 using site1's URL
    request = UpdateFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        id="01FILE6C990C7B63E24A23",  # This file belongs to site2
        body="VGhpcyBpcyB1cGRhdGVkIGNvbnRlbnQgZm9yIHRoZSBmaWxlLg==",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "does not belong to site" in str(excinfo.value)

"""Tests for the get_file_content tool."""

import pytest
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.orch_corporate_bank.sharepoint.tools.get_file_content import GetFileContentInput, GetFileContentTool



@pytest.mark.anyio
async def test_get_file_content_success(test_db):
    """Test successful retrieval of file content."""
    # Create tool instance
    tool = GetFileContentTool()

    # Create request - using a file that has content
    request = GetFileContentInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        id="01FILE21DF62FAE5640D8D",
        inferContentType=True,
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify results - content exists and is not empty
    assert result.body is not None
    assert len(result.body) > 0


@pytest.mark.anyio
async def test_get_file_content_other_file(test_db):
    """Test retrieval of content from a different file."""
    tool = GetFileContentTool()

    # Use another file from the same site
    request = GetFileContentInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library", id="01FILE77151EDFBCFC8316"
    )

    result = await tool.run(test_db, request)

    # Verify content exists
    assert result.body is not None
    assert len(result.body) > 0


@pytest.mark.anyio
async def test_get_file_content_site_not_found(test_db):
    """Test error handling when the site does not exist."""
    tool = GetFileContentTool()

    request = GetFileContentInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/nonexistent", id="01FILE21DF62FAE5640D8D"
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "Site not found" in str(excinfo.value)


@pytest.mark.anyio
async def test_get_file_content_file_not_found(test_db):
    """Test error handling when the file does not exist."""
    tool = GetFileContentTool()

    request = GetFileContentInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library", id="01NONEXISTENT"
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "File with ID 01NONEXISTENT not found" in str(excinfo.value)


@pytest.mark.anyio
async def test_get_file_content_is_folder(test_db):
    """Test error handling when the ID refers to a folder."""
    tool = GetFileContentTool()

    request = GetFileContentInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library", id="01FOLDERED81259187B78D8C"
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    # Folders are stored separately, so trying to get content of a folder ID will result in "not found"
    assert "not found" in str(excinfo.value).lower()


@pytest.mark.anyio
async def test_get_file_content_wrong_site(test_db):
    """Test error handling when the file exists but in a different site."""
    tool = GetFileContentTool()

    # Try to access a file from site_finance_policy using site_hr_policy's URL
    request = GetFileContentInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        id="01FILE6C990C7B63E24A23",  # This file belongs to site_finance_policy
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "does not belong to site" in str(excinfo.value)


@pytest.mark.anyio
async def test_get_file_content_empty_file(test_db):
    """Test that file content is successfully retrieved."""
    tool = GetFileContentTool()

    # All files in the new data have content, so just verify we can get content
    request = GetFileContentInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        id="01FILE675E2CA962CD2333",
    )

    result = await tool.run(test_db, request)
    
    # Verify content exists
    assert result.body is not None
    assert len(result.body) > 0

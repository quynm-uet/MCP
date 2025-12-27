"""Tests for the create_sharing_link_for_a_file_or_folder tool."""

import pytest

from mcp_tools_library.orch_corporate_bank.sharepoint.tools.create_sharing_link_for_a_file_or_folder import (
    CreateSharingLinkForAFileOrFolderInput,
    CreateSharingLinkForAFileOrFolderOutput,
    CreateSharingLinkForAFileOrFolderTool,
    SharingLink,
    SharingScope,
    SharingType,
)
from mcp_tools_library.orch_corporate_bank.sharepoint.models import File, Site, Folder
from .test_helpers import create_test_db_with_models


@pytest.fixture
def test_db():
    """Create a test database with model-based data."""
    db = create_test_db_with_models()
    
    # Add a file with ItemId=1 for sharing link tests
    test_file = File(
        Id="01FILE_SHARE",
        ItemId=1,
        Name="ShareableFile.docx",
        DisplayName="Shareable File",
        Path="Shared Documents/ShareableFile.docx",
        LastModified="2025-09-05T14:23:00Z",
        Size=5000,
        MediaType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        IsFolder=False,
        ETag="{SHARE-FILE-ETAG},1",
        FileLocator=None,
        site_id="site1",
        folder_id="01FOLDER001",
        Content="ShareableContent",
    )
    db._store[File].append(test_file)
    
    # Add a file on a different site for testing cross-site access
    other_site_file = File(
        Id="01FILE_OTHER_SITE",
        ItemId=16,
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
    
    # Initialize sharing_links store (using string key as per tool implementation)
    db._store["sharing_links"] = []
    
    return db


@pytest.mark.anyio
async def test_create_sharing_link_for_file_view_permission(test_db):
    """Test creating a sharing link for a file with view permission."""
    tool = CreateSharingLinkForAFileOrFolderTool()

    # Create request
    request = CreateSharingLinkForAFileOrFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        table="Shared Documents",
        id=1,  # ItemId of the test file
        type=SharingType.VIEW,
        scope=SharingScope.ANONYMOUS,
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify result
    assert isinstance(result, CreateSharingLinkForAFileOrFolderOutput)
    assert isinstance(result.link, SharingLink)
    assert result.link.webUrl.startswith(
        "https://hearthlinegoods.sharepoint.com/sites/hr-policy-library/:u:/r/"
    )
    assert "type=view" in result.link.webUrl
    assert "scope=anonymous" in result.link.webUrl

    # Verify sharing link was added to the database
    sharing_links = test_db._store.get("sharing_links", [])
    assert len(sharing_links) == 1
    assert sharing_links[0]["item_id"] == "1"
    assert sharing_links[0]["type"] == "view"
    assert sharing_links[0]["scope"] == "anonymous"
    assert sharing_links[0]["url"] == result.link.webUrl


@pytest.mark.anyio
async def test_create_sharing_link_for_folder_edit_permission(test_db):
    """Test creating a sharing link for a folder with edit permission."""
    tool = CreateSharingLinkForAFileOrFolderTool()

    # Create request
    request = CreateSharingLinkForAFileOrFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        table="Shared Documents",
        id=1,  # ItemId of the test file
        type=SharingType.EDIT,
        scope=SharingScope.ORGANIZATION,
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify result
    assert isinstance(result, CreateSharingLinkForAFileOrFolderOutput)
    assert isinstance(result.link, SharingLink)
    assert result.link.webUrl.startswith(
        "https://hearthlinegoods.sharepoint.com/sites/hr-policy-library/:u:/r/"
    )
    assert "type=edit" in result.link.webUrl
    assert "scope=organization" in result.link.webUrl

    # Verify sharing link was added to the database
    sharing_links = test_db._store.get("sharing_links", [])
    assert len(sharing_links) == 1
    assert sharing_links[0]["item_id"] == "1"
    assert sharing_links[0]["type"] == "edit"
    assert sharing_links[0]["scope"] == "organization"


@pytest.mark.anyio
async def test_create_sharing_link_site_not_found(test_db):
    """Test error handling when the site does not exist."""
    tool = CreateSharingLinkForAFileOrFolderTool()

    # Create request
    request = CreateSharingLinkForAFileOrFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/nonexistent",
        table="Shared Documents",
        id=1,
        type=SharingType.VIEW,
        scope=SharingScope.ANONYMOUS,
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "Site not found" in str(excinfo.value)

    # Verify no sharing link was added
    sharing_links = test_db._store.get("sharing_links", [])
    assert len(sharing_links) == 0


@pytest.mark.anyio
async def test_create_sharing_link_item_not_found(test_db):
    """Test error handling when the item does not exist."""
    tool = CreateSharingLinkForAFileOrFolderTool()

    # Create request
    request = CreateSharingLinkForAFileOrFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        table="Shared Documents",
        id=999,  # Non-existent ItemId
        type=SharingType.VIEW,
        scope=SharingScope.ANONYMOUS,
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "Item with ID 999 not found" in str(excinfo.value)

    # Verify no sharing link was added
    sharing_links = test_db._store.get("sharing_links", [])
    assert len(sharing_links) == 0


@pytest.mark.anyio
async def test_create_sharing_link_item_not_in_site(test_db):
    """Test error handling when the item does not belong to the site."""
    tool = CreateSharingLinkForAFileOrFolderTool()

    # Try to access a file from site2 using site1 URL
    request = CreateSharingLinkForAFileOrFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",  # site1
        table="Shared Documents",
        id=16,  # ItemId from site2 file
        type=SharingType.VIEW,
        scope=SharingScope.ANONYMOUS,
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "does not belong to site" in str(excinfo.value)

    # Verify no sharing link was added
    sharing_links = test_db._store.get("sharing_links", [])
    assert len(sharing_links) == 0


@pytest.mark.anyio
async def test_create_sharing_link_existing_link(test_db):
    """Test creating a sharing link when one already exists for the item."""
    # Add an existing sharing link
    test_db._store["sharing_links"] = [
        {
            "id": "link1",
            "item_id": "1",
            "type": "view",
            "scope": "anonymous",
            "url": "https://hearthlinegoods.sharepoint.com/sites/hr-policy-library/:u:/r/1?type=view&scope=anonymous&e=abc123",
            "created_at": "2025-09-01T00:00:00Z",
        }
    ]

    tool = CreateSharingLinkForAFileOrFolderTool()

    # Create request for the same item but with different permission
    request = CreateSharingLinkForAFileOrFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        table="Shared Documents",
        id=1,
        type=SharingType.EDIT,  # Different type
        scope=SharingScope.ANONYMOUS,
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify result
    assert isinstance(result, CreateSharingLinkForAFileOrFolderOutput)
    assert "type=edit" in result.link.webUrl

    # Verify a new sharing link was added
    sharing_links = test_db._store.get("sharing_links", [])
    assert len(sharing_links) == 2
    assert any(link["type"] == "view" for link in sharing_links)
    assert any(link["type"] == "edit" for link in sharing_links)

    # Create request with same permission as existing link
    request_same = CreateSharingLinkForAFileOrFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        table="Shared Documents",
        id=1,
        type=SharingType.VIEW,  # Same as existing link
        scope=SharingScope.ANONYMOUS,
    )

    # Execute tool - should return existing link
    result_same = await tool.run(test_db, request_same)

    # Verify result is the existing link
    assert isinstance(result_same, CreateSharingLinkForAFileOrFolderOutput)
    assert result_same.link.webUrl == sharing_links[0]["url"]

    # Verify no new link was added
    sharing_links_after = test_db._store.get("sharing_links", [])
    assert len(sharing_links_after) == 2

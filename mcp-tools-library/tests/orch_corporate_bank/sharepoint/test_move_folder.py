"""Tests for the move_folder tool."""

import datetime

import pytest

from mcp_tools_library.orch_corporate_bank.sharepoint.tools.move_folder import MoveFolderInput, MoveFolderOutput, MoveFolderTool
from mcp_tools_library.orch_corporate_bank.sharepoint.models import Site, Folder, File
from .test_helpers import create_test_db_with_models


@pytest.fixture
def test_db():
    """Create a test database with model-based data."""
    db = create_test_db_with_models()
    
    # Add test files for move_folder tests
    test_file1 = File(
        Id="01FILE001",
        ItemId=1,
        Name="Document.docx",
        DisplayName="Document",
        Path="Shared Documents/Reports/Document.docx",
        LastModified="2025-09-05T14:23:00Z",
        Size=12345,
        MediaType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        IsFolder=False,
        ETag="{3D0A1234-0B16-45EA-8E9C-8A370002D9B4},1",
        FileLocator=None,
        site_id="site1",
        folder_id="01FOLDER002",  # Reports folder
        Content="TestContent1",
    )
    db._store[File].append(test_file1)
    
    test_file2 = File(
        Id="01FILE002",
        ItemId=2,
        Name="Q1Report.xlsx",
        DisplayName="Q1 Report",
        Path="Shared Documents/Reports/2024/Q1/Q1Report.xlsx",
        LastModified="2025-09-06T14:23:00Z",
        Size=23456,
        MediaType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        IsFolder=False,
        ETag="{4E1B2345-1C27-56FB-9F0D-9B481113E0C5},1",
        FileLocator=None,
        site_id="site1",
        folder_id="01FOLDER005",  # Q1 folder
        Content="TestContent2",
    )
    db._store[File].append(test_file2)
    
    test_file3 = File(
        Id="01FILE003",
        ItemId=3,
        Name="Summary.pptx",
        DisplayName="Q1 Summary",
        Path="Shared Documents/Reports/2024/Summary.pptx",
        LastModified="2025-09-07T14:23:00Z",
        Size=34567,
        MediaType="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        IsFolder=False,
        ETag="{5F2C3456-2D38-67FC-0G1E-0C592224H4F0},1",
        FileLocator=None,
        site_id="site1",
        folder_id="01FOLDER004",  # 2024 folder
        Content="TestContent3",
    )
    db._store[File].append(test_file3)
    
    return db


@pytest.mark.anyio
async def test_move_folder_success(test_db):
    """Test successful moving of a folder and its contents."""
    tool = MoveFolderTool()

    # Get initial counts
    initial_folders = test_db.get_all(Folder)
    initial_files = test_db.get_all(File)

    # Create request to move Reports folder to Archive
    request = MoveFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01FOLDER002",  # Reports folder
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Archive",
        nameConflictBehavior=0,  # Fail on conflict
        name="Reports_Moved",
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify result contains the new folder info
    assert isinstance(result, MoveFolderOutput)
    assert result.Id is not None
    assert result.Name == "Reports_Moved"
    assert result.Path == "Shared Documents/Archive/Reports_Moved"
    assert result.IsFolder is True

    # Verify folders were moved
    folders_after = test_db.get_all(Folder)
    assert len(folders_after) == len(initial_folders)  # Same count after move

    # Verify original folder is gone
    assert not any(f.Id == "01FOLDER002" for f in folders_after)


@pytest.mark.anyio
async def test_move_folder_different_site_success(test_db):
    """Test moving a folder to a different site."""
    tool = MoveFolderTool()

    request = MoveFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01FOLDER002",  # Reports folder
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/finance-policy-library",
        destinationFolderPath="Shared Documents",
        nameConflictBehavior=0,
        name="Reports_Moved",
    )

    result = await tool.run(test_db, request)

    assert isinstance(result, MoveFolderOutput)
    assert result.Name == "Reports_Moved"
    assert result.Path == "Shared Documents/Reports_Moved"


@pytest.mark.anyio
async def test_move_folder_source_not_found(test_db):
    """Test error handling when the source folder does not exist."""
    tool = MoveFolderTool()

    request = MoveFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01NONEXISTENT",
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Archive",
        nameConflictBehavior=0,
        name="Reports_Moved",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "Source folder with ID 01NONEXISTENT not found" in str(excinfo.value)


@pytest.mark.anyio
async def test_move_folder_target_not_found(test_db):
    """Test error handling when the target folder does not exist."""
    tool = MoveFolderTool()

    request = MoveFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01FOLDER002",
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/NonexistentFolder",
        nameConflictBehavior=0,
        name="Reports_Moved",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "Target folder not found" in str(excinfo.value)


@pytest.mark.anyio
async def test_move_folder_name_exists(test_db):
    """Test error handling when a folder with the same name already exists."""
    tool = MoveFolderTool()

    # Create a folder with the same name in the target location
    existing_folder = Folder(
        Id="01FOLDER_EXISTING",
        Name="Reports_Moved",
        DisplayName="Reports Moved",
        Path="Shared Documents/Archive/Reports_Moved",
        LastModified="2025-09-08T14:23:00Z",
        Size=0,
        MediaType="application/vnd.ms-folder",
        IsFolder=True,
        ETag="{EXISTING-FOLDER-ETAG},1",
        FileLocator=None,
        site_id="site1",
        parent_id="01FOLDER003",  # Archive folder
    )
    test_db._store[Folder].append(existing_folder)

    request = MoveFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01FOLDER002",
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Archive",
        nameConflictBehavior=0,  # Fail on conflict
        name="Reports_Moved",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "already exists in the target folder" in str(excinfo.value)


@pytest.mark.anyio
async def test_move_empty_folder(test_db):
    """Test moving an empty folder."""
    tool = MoveFolderTool()

    # Create an empty folder
    empty_folder = Folder(
        Id="01FOLDER_EMPTY",
        Name="EmptyFolder",
        DisplayName="Empty Folder",
        Path="Shared Documents/EmptyFolder",
        LastModified="2025-09-08T14:23:00Z",
        Size=0,
        MediaType="application/vnd.ms-folder",
        IsFolder=True,
        ETag="{EMPTY-FOLDER-ETAG},1",
        FileLocator=None,
        site_id="site1",
        parent_id="01FOLDER001",  # Shared Documents
    )
    test_db._store[Folder].append(empty_folder)

    initial_folders = test_db.get_all(Folder)
    initial_files = test_db.get_all(File)

    request = MoveFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01FOLDER_EMPTY",
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Archive",
        nameConflictBehavior=0,
        name="EmptyFolder_Moved",
    )

    result = await tool.run(test_db, request)

    assert isinstance(result, MoveFolderOutput)
    assert result.Name == "EmptyFolder_Moved"
    assert result.Path == "Shared Documents/Archive/EmptyFolder_Moved"

    # Verify folder count remains the same
    folders_after = test_db.get_all(Folder)
    assert len(folders_after) == len(initial_folders)

    # Verify file count remains the same
    files_after = test_db.get_all(File)
    assert len(files_after) == len(initial_files)


@pytest.mark.anyio
async def test_move_folder_with_name_conflict_rename(test_db):
    """Test moving a folder with name conflict and nameConflictBehavior=1 (rename)."""
    tool = MoveFolderTool()

    # Create a folder with the same name in the target location
    existing_folder = Folder(
        Id="01FOLDER_EXISTING",
        Name="Reports_Conflict",
        DisplayName="Reports Conflict",
        Path="Shared Documents/Archive/Reports_Conflict",
        LastModified="2025-09-08T14:23:00Z",
        Size=0,
        MediaType="application/vnd.ms-folder",
        IsFolder=True,
        ETag="{EXISTING-FOLDER-ETAG},1",
        FileLocator=None,
        site_id="site1",
        parent_id="01FOLDER003",
    )
    test_db._store[Folder].append(existing_folder)

    request = MoveFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01FOLDER002",
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Archive",
        nameConflictBehavior=1,  # Rename
        name="Reports_Conflict",
    )

    result = await tool.run(test_db, request)

    assert isinstance(result, MoveFolderOutput)
    assert "_copy" in result.Name or result.Name != "Reports_Conflict"


@pytest.mark.anyio
async def test_move_folder_with_name_conflict_replace(test_db):
    """Test moving a folder with name conflict and nameConflictBehavior=2 (replace)."""
    tool = MoveFolderTool()

    # Create a folder with the same name in the target location
    existing_folder = Folder(
        Id="01FOLDER_EXISTING",
        Name="Reports_Replace",
        DisplayName="Reports Replace",
        Path="Shared Documents/Archive/Reports_Replace",
        LastModified="2025-09-08T14:23:00Z",
        Size=0,
        MediaType="application/vnd.ms-folder",
        IsFolder=True,
        ETag="{EXISTING-FOLDER-ETAG},1",
        FileLocator=None,
        site_id="site1",
        parent_id="01FOLDER003",
    )
    test_db._store[Folder].append(existing_folder)

    request = MoveFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01FOLDER002",
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Archive",
        nameConflictBehavior=2,  # Replace
        name="Reports_Replace",
    )

    result = await tool.run(test_db, request)

    assert isinstance(result, MoveFolderOutput)
    assert result.Name == "Reports_Replace"
    assert result.Id != "01FOLDER_EXISTING"  # Should be a new ID


@pytest.mark.anyio
async def test_move_folder_into_itself(test_db):
    """Test error handling when trying to move a folder into itself."""
    tool = MoveFolderTool()

    request = MoveFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01FOLDER002",  # Reports
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Reports",  # Same as source
        nameConflictBehavior=0,
        name="Reports_Moved",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "Cannot move a folder into itself" in str(excinfo.value)


@pytest.mark.anyio
async def test_move_folder_into_its_subfolder(test_db):
    """Test error handling when trying to move a folder into its subfolder."""
    tool = MoveFolderTool()

    request = MoveFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01FOLDER002",  # Reports
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Reports/2024",  # Subfolder of Reports
        nameConflictBehavior=0,
        name="Reports_Moved",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "Cannot move a folder into one of its own subfolders" in str(excinfo.value)

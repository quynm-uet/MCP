"""Tests for the copy_folder tool."""

import pytest

from mcp_tools_library.orch_corporate_bank.sharepoint.tools.copy_folder import CopyFolderInput, CopyFolderOutput, CopyFolderTool
from mcp_tools_library.orch_corporate_bank.sharepoint.models import Site, Folder, File
from .test_helpers import create_test_db_with_models


@pytest.fixture
def test_db():
    """Create a test database with model-based data."""
    db = create_test_db_with_models()
    
    # Adjust existing files to be in correct folders for copy tests
    # File 01FILE001 in Reports folder (01FOLDER002)
    # File 01FILE002 in Q1 folder (01FOLDER005)  
    # File 01FILE003 in 2024 folder (01FOLDER004)
    files = db.get_all(File)
    for f in files:
        if f.Id == "01FILE001":
            # Move to Reports folder
            f.folder_id = "01FOLDER002"
            f.Path = "Shared Documents/Reports/Document.docx"
        elif f.Id == "01FILE002":
            # Move to Q1 folder
            f.folder_id = "01FOLDER005"
            f.Path = "Shared Documents/Reports/2024/Q1/Q1Report.xlsx"
        elif f.Id == "01FILE003":
            # Move to 2024 folder
            f.folder_id = "01FOLDER004"
            f.Path = "Shared Documents/Reports/2024/Summary.pptx"
    
    return db


@pytest.mark.anyio
async def test_copy_folder_success(test_db):
    """Test successful copying of a folder and its contents."""
    tool = CopyFolderTool()

    # Get initial counts
    initial_folders = test_db.get_all(Folder)
    initial_files = test_db.get_all(File)

    # Create request to copy Reports folder (with subfolders) to Archive
    request = CopyFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01FOLDER002",  # Reports folder
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Archive",
        nameConflictBehavior=0,  # Fail on conflict
        name="Reports_Copy",
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify result contains the new folder info
    assert isinstance(result, CopyFolderOutput)
    assert result.Id is not None
    assert result.Name == "Reports_Copy"
    assert result.DisplayName is not None
    assert result.Path == "Shared Documents/Archive/Reports_Copy"
    assert result.LastModified is not None
    assert result.Size == 0
    assert result.MediaType == "application/vnd.ms-folder"
    assert result.IsFolder is True
    assert result.ETag is not None

    # Verify new folders were created
    folders_after = test_db.get_all(Folder)
    # Original + 3 new folders (Reports_Copy, 2024, Q1)
    assert len(folders_after) == len(initial_folders) + 3

    # Find the new root folder
    new_root_folder = next(
        (f for f in folders_after if f.Name == "Reports_Copy"), None
    )
    assert new_root_folder is not None
    assert new_root_folder.Path == "Shared Documents/Archive/Reports_Copy"
    assert new_root_folder.parent_id == "01FOLDER003"  # Archive folder

    # Find the new 2024 subfolder
    new_2024_folder = next(
        (
            f
            for f in folders_after
            if f.parent_id == new_root_folder.Id and f.Name == "2024"
        ),
        None,
    )
    assert new_2024_folder is not None

    # Find the new Q1 subfolder
    new_q1_folder = next(
        (
            f
            for f in folders_after
            if f.parent_id == new_2024_folder.Id and f.Name == "Q1"
        ),
        None,
    )
    assert new_q1_folder is not None

    # Verify files were copied
    files_after = test_db.get_all(File)
    # Original + 3 new files (Document.docx, Q1Report.xlsx, Summary.pptx)
    assert len(files_after) == len(initial_files) + 3

    # Check that each file was copied to the correct folder
    root_file = next(
        (
            f
            for f in files_after
            if f.folder_id == new_root_folder.Id and f.Name == "Document.docx"
        ),
        None,
    )
    assert root_file is not None

    q1_file = next(
        (
            f
            for f in files_after
            if f.folder_id == new_q1_folder.Id and f.Name == "Q1Report.xlsx"
        ),
        None,
    )
    assert q1_file is not None

    folder_2024_file = next(
        (
            f
            for f in files_after
            if f.folder_id == new_2024_folder.Id and f.Name == "Summary.pptx"
        ),
        None,
    )
    assert folder_2024_file is not None


@pytest.mark.anyio
async def test_copy_folder_different_site_success(test_db):
    """Test when trying to copy to a different site."""
    tool = CopyFolderTool()

    # Create request that tries to copy to a different site
    request = CopyFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01FOLDER002",  # Reports folder
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/finance-policy-library",  # Different site
        destinationFolderPath="Shared Documents",  # This path exists on both sites
        nameConflictBehavior=0,  # Fail on conflict
        name="Reports_Copy",
    )

    # Get initial counts
    initial_folders = test_db.get_all(Folder)
    initial_files = test_db.get_all(File)

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify result contains the new folder info
    assert isinstance(result, CopyFolderOutput)
    assert result.Id is not None
    assert result.Name == "Reports_Copy"
    assert result.DisplayName is not None
    assert result.Path == "Shared Documents/Reports_Copy"
    assert result.LastModified is not None
    assert result.Size == 0
    assert result.MediaType == "application/vnd.ms-folder"
    assert result.IsFolder is True
    assert result.ETag is not None

    # Verify new folders were created
    folders_after = test_db.get_all(Folder)
    # Original + 3 new folders (Reports_Copy, 2024, Q1)
    assert len(folders_after) == len(initial_folders) + 3

    # Find the new root folder
    new_root_folder = next(
        (f for f in folders_after if f.Name == "Reports_Copy"), None
    )
    assert new_root_folder is not None
    assert new_root_folder.Path == "Shared Documents/Reports_Copy"
    assert new_root_folder.parent_id == "01FOLDER006"  # Shared Documents on site2

    # Find the new 2024 subfolder
    new_2024_folder = next(
        (
            f
            for f in folders_after
            if f.parent_id == new_root_folder.Id and f.Name == "2024"
        ),
        None,
    )
    assert new_2024_folder is not None

    # Find the new Q1 subfolder
    new_q1_folder = next(
        (
            f
            for f in folders_after
            if f.parent_id == new_2024_folder.Id and f.Name == "Q1"
        ),
        None,
    )
    assert new_q1_folder is not None

    # Verify files were copied
    files_after = test_db.get_all(File)
    # Original + 3 new files (Document.docx, Q1Report.xlsx, Summary.pptx)
    assert len(files_after) == len(initial_files) + 3


@pytest.mark.anyio
async def test_copy_folder_source_not_found(test_db):
    """Test error handling when the source folder does not exist."""
    tool = CopyFolderTool()

    request = CopyFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01NONEXISTENT",
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Archive",
        nameConflictBehavior=0,  # Fail on conflict
        name="Reports_Copy",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "Source folder with ID 01NONEXISTENT not found" in str(excinfo.value)


@pytest.mark.anyio
async def test_copy_folder_target_not_found(test_db):
    """Test error handling when the target folder does not exist."""
    tool = CopyFolderTool()

    request = CopyFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01FOLDER002",  # Reports folder
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/NonexistentFolder",
        nameConflictBehavior=0,  # Fail on conflict
        name="Reports_Copy",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "Target folder not found" in str(excinfo.value)


@pytest.mark.anyio
async def test_copy_folder_name_exists(test_db):
    """Test error handling when a folder with the same name already exists in the target folder."""
    tool = CopyFolderTool()

    # Create a folder with the same name in the target location
    existing_folder = Folder(
        Id="01FOLDER007",
        Name="Reports_Copy",
        DisplayName="Reports Copy",
        Path="Shared Documents/Archive/Reports_Copy",
        LastModified="2025-09-08T14:23:00Z",
        Size=0,
        MediaType="application/vnd.ms-folder",
        IsFolder=True,
        ETag="{K2I9901J-3J5K-0789-GL9G-JG5IIHG9L7J3},1",
        FileLocator=None,
        site_id="site1",
        parent_id="01FOLDER003",  # Archive folder
    )
    test_db._store[Folder].append(existing_folder)

    # Try to create a folder with the same name
    request = CopyFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01FOLDER002",  # Reports folder
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Archive",
        nameConflictBehavior=0,  # Fail on conflict
        name="Reports_Copy",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "already exists in the target folder" in str(excinfo.value)


@pytest.mark.anyio
async def test_copy_folder_empty(test_db):
    """Test copying an empty folder."""
    tool = CopyFolderTool()

    # Create an empty folder with a unique ID
    empty_folder = Folder(
        Id="01FOLDER_EMPTY_TEST",
        Name="EmptyFolder",
        DisplayName="Empty Folder",
        Path="Shared Documents/EmptyFolder",
        LastModified="2025-09-08T14:23:00Z",
        Size=0,
        MediaType="application/vnd.ms-folder",
        IsFolder=True,
        ETag="{L3J0012K-4K6L-1890-HM0H-KH6JJIH0M8K4},1",
        FileLocator=None,
        site_id="site1",
        parent_id="01FOLDER001",  # Shared Documents
    )
    test_db._store[Folder].append(empty_folder)

    # Get initial counts
    initial_folders = test_db.get_all(Folder)
    initial_files = test_db.get_all(File)

    # Create request to copy the empty folder
    request = CopyFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01FOLDER_EMPTY_TEST",  # Empty folder
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Archive",
        nameConflictBehavior=0,  # Fail on conflict
        name="EmptyFolder_Copy",
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify result contains the new folder info
    assert isinstance(result, CopyFolderOutput)
    assert result.Id is not None
    assert result.Name == "EmptyFolder_Copy"
    assert result.DisplayName is not None
    assert result.Path == "Shared Documents/Archive/EmptyFolder_Copy"

    # Verify only one new folder was created
    folders_after = test_db.get_all(Folder)
    assert len(folders_after) == len(initial_folders) + 1

    # Verify no new files were created
    files_after = test_db.get_all(File)
    assert len(files_after) == len(initial_files)


@pytest.mark.anyio
async def test_copy_folder_with_name_conflict_rename(test_db):
    """Test copying a folder with name conflict and nameConflictBehavior=1 (rename)."""
    tool = CopyFolderTool()

    # Create a folder with the same name in the target location (unique ID)
    existing_folder = Folder(
        Id="01FOLDER_CONFLICT_RENAME",
        Name="Reports_Copy",
        DisplayName="Reports Copy",
        Path="Shared Documents/Archive/Reports_Copy",
        LastModified="2025-09-08T14:23:00Z",
        Size=0,
        MediaType="application/vnd.ms-folder",
        IsFolder=True,
        ETag="{K2I9901J-3J5K-0789-GL9G-JG5IIHG9L7J3},1",
        FileLocator=None,
        site_id="site1",
        parent_id="01FOLDER003",  # Archive folder
    )
    test_db._store[Folder].append(existing_folder)

    # Get initial counts
    initial_folders = test_db.get_all(Folder)

    # Try to create a folder with the same name but with nameConflictBehavior=1 (rename)
    request = CopyFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01FOLDER002",  # Reports folder
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Archive",
        nameConflictBehavior=1,  # Rename
        name="Reports_Copy",
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify result
    assert isinstance(result, CopyFolderOutput)
    assert result.Id is not None
    assert result.Name == "Reports_Copy_copy"

    # Verify a new folder was created
    folders_after = test_db.get_all(Folder)
    # Original folders + original Reports_Copy + new Reports_Copy_copy + 2 subfolders (2024, Q1)
    assert len(folders_after) == len(initial_folders) + 3

    # Find the new folder
    new_folder = next((f for f in folders_after if f.Id == result.Id), None)
    assert new_folder is not None
    assert new_folder.Name == "Reports_Copy_copy"
    assert new_folder.Path == "Shared Documents/Archive/Reports_Copy_copy"


@pytest.mark.anyio
async def test_copy_folder_with_name_conflict_replace(test_db):
    """Test copying a folder with name conflict and nameConflictBehavior=2 (replace)."""
    tool = CopyFolderTool()

    # Create a folder with the same name in the target location (unique ID)
    existing_folder = Folder(
        Id="01FOLDER_CONFLICT_REPLACE",
        Name="Reports_Replace",
        DisplayName="Reports Replace",
        Path="Shared Documents/Archive/Reports_Replace",
        LastModified="2025-09-08T14:23:00Z",
        Size=0,
        MediaType="application/vnd.ms-folder",
        IsFolder=True,
        ETag="{K2I9901J-3J5K-0789-GL9G-JG5IIHG9L7J3},1",
        FileLocator=None,
        site_id="site1",
        parent_id="01FOLDER003",  # Archive folder
    )
    test_db._store[Folder].append(existing_folder)

    # Get initial counts
    initial_folders = test_db.get_all(Folder)

    # Create request with nameConflictBehavior=2 (replace)
    request = CopyFolderInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFolderId="01FOLDER002",  # Reports folder
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Archive",
        nameConflictBehavior=2,  # Replace
        name="Reports_Replace",
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify result
    assert isinstance(result, CopyFolderOutput)
    assert result.Id is not None
    assert result.Name == "Reports_Replace"
    assert result.Id != "01FOLDER_CONFLICT_REPLACE"  # Should have a new ID

    # Verify folders were replaced properly
    folders_after = test_db.get_all(Folder)
    # Original folders - existing Reports_Replace + new Reports_Replace + 2 subfolders (2024, Q1)
    assert len(folders_after) == len(initial_folders) - 1 + 3

    # Make sure the old folder is gone
    assert not any(f.Id == "01FOLDER_CONFLICT_REPLACE" for f in folders_after)

    # Find the new folder
    new_folder = next((f for f in folders_after if f.Id == result.Id), None)
    assert new_folder is not None
    assert new_folder.Name == "Reports_Replace"
    assert new_folder.Path == "Shared Documents/Archive/Reports_Replace"

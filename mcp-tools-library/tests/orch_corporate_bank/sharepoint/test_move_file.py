"""Tests for the move_file tool."""

import copy
import datetime

import pytest

from mcp_tools_library.orch_corporate_bank.sharepoint.tools.move_file import MoveFileInput, MoveFileOutput, MoveFileTool
from mcp_tools_library.orch_corporate_bank.sharepoint.models import Site, File, Folder
from .test_helpers import create_test_db_with_models


@pytest.fixture
def test_db():
    """Create a test database with model-based data."""
    db = create_test_db_with_models()
    
    # Add a specific test file with known properties
    test_file = File(
        Id="01FILEA1D8B6FAEC3BAD26",
        ItemId=100,
        Name="Document.docx",
        DisplayName="Document",
        Path="Shared Documents/Document.docx",
        LastModified="2025-09-05T14:23:00Z",
        Size=14055,
        MediaType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        IsFolder=False,
        ETag="{TEST-FILE-ETAG},1",
        FileLocator=None,
        site_id="site1",
        folder_id="01FOLDER001",  # Shared Documents
        Content="TestContent123",
    )
    db._store[File].append(test_file)
    
    return db


@pytest.mark.anyio
async def test_move_file_same_site_success(test_db):
    """Test successful moving of a file to a different folder in the same site."""
    tool = MoveFileTool()

    # Get initial file count
    initial_files = test_db.get_all(File)
    original_file = next(f for f in initial_files if f.Id == "01FILEA1D8B6FAEC3BAD26")
    original_content = original_file.Content

    # Create request
    request = MoveFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFileId="01FILEA1D8B6FAEC3BAD26",
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Reports",  # Reports folder
        nameConflictBehavior=0,  # Fail on conflict
        name="Document_Moved.docx",
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify result
    assert isinstance(result, MoveFileOutput)
    assert result.Id is not None
    assert result.Id != "01FILEA1D8B6FAEC3BAD26"  # New file should have a different ID
    assert result.Name == "Document_Moved.docx"
    assert result.DisplayName is not None
    assert result.Path == "Shared Documents/Reports/Document_Moved.docx"
    assert result.IsFolder is False

    # Verify files count remains the same
    files_after = test_db.get_all(File)
    assert len(files_after) == len(initial_files)

    # Verify original file is gone
    assert not any(f.Id == "01FILEA1D8B6FAEC3BAD26" for f in files_after)

    # Find the new file
    new_file = next((f for f in files_after if f.Id == result.Id), None)
    assert new_file is not None
    assert new_file.Name == "Document_Moved.docx"
    assert new_file.Path == "Shared Documents/Reports/Document_Moved.docx"
    assert new_file.folder_id == "01FOLDER002"  # Reports folder
    assert new_file.Content == original_content  # Content should be copied


@pytest.mark.anyio
async def test_move_file_different_site_success(test_db):
    """Test trying to move to a different site."""
    tool = MoveFileTool()

    # Get initial file count
    initial_files = test_db.get_all(File)

    # Create request that moves to a different site
    request = MoveFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFileId="01FILEA1D8B6FAEC3BAD26",
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/finance-policy-library",  # Different site
        destinationFolderPath="Shared Documents",  # Root folder on site2
        nameConflictBehavior=0,  # Fail on conflict
        name="Document_Moved.docx",
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify result
    assert isinstance(result, MoveFileOutput)
    assert result.Id is not None
    assert result.Id != "01FILEA1D8B6FAEC3BAD26"
    assert result.Name == "Document_Moved.docx"
    assert result.Path == "Shared Documents/Document_Moved.docx"
    assert result.IsFolder is False

    # Verify files count remains the same
    files_after = test_db.get_all(File)
    assert len(files_after) == len(initial_files)

    # Verify original file is gone
    assert not any(f.Id == "01FILEA1D8B6FAEC3BAD26" for f in files_after)

    # Find the new file
    new_file = next((f for f in files_after if f.Id == result.Id), None)
    assert new_file is not None
    assert new_file.folder_id == "01FOLDER006"  # Shared Documents on site2


@pytest.mark.anyio
async def test_move_file_source_not_found(test_db):
    """Test error handling when the source file does not exist."""
    tool = MoveFileTool()

    request = MoveFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFileId="01NONEXISTENT",
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Reports",
        nameConflictBehavior=0,
        name="Document_Moved.docx",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "File with ID 01NONEXISTENT not found" in str(excinfo.value)


@pytest.mark.anyio
async def test_move_file_target_folder_not_found(test_db):
    """Test error handling when the target folder does not exist."""
    tool = MoveFileTool()

    request = MoveFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFileId="01FILEA1D8B6FAEC3BAD26",
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/NonexistentFolder",
        nameConflictBehavior=0,
        name="Document_Moved.docx",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "Target folder not found" in str(excinfo.value)

    # Verify the file was not deleted
    files = test_db.get_all(File)
    assert any(f.Id == "01FILEA1D8B6FAEC3BAD26" for f in files)


@pytest.mark.anyio
async def test_move_file_name_exists(test_db):
    """Test error handling when a file with the same name already exists in the target folder."""
    tool = MoveFileTool()

    # Create a file in the destination folder with the same name
    conflict_file = File(
        Id="01FILE_CONFLICT",
        ItemId=200,
        Name="Document_Moved.docx",
        DisplayName="Document Moved",
        Path="Shared Documents/Reports/Document_Moved.docx",
        LastModified=datetime.datetime.now().isoformat(),
        Size=5000,
        MediaType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        IsFolder=False,
        ETag="{CONFLICT-ETAG},1",
        FileLocator=None,
        site_id="site1",
        folder_id="01FOLDER002",  # Reports folder
        Content="ConflictContent",
    )
    test_db._store[File].append(conflict_file)

    # Try to move a file with the same name
    request = MoveFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFileId="01FILEA1D8B6FAEC3BAD26",
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Reports",
        nameConflictBehavior=0,  # Fail on conflict
        name="Document_Moved.docx",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "already exists in the target folder" in str(excinfo.value)

    # Verify the file was not deleted
    files = test_db.get_all(File)
    assert any(f.Id == "01FILEA1D8B6FAEC3BAD26" for f in files)


@pytest.mark.anyio
async def test_move_file_to_same_folder(test_db):
    """Test moving a file within the same folder but with a different name."""
    tool = MoveFileTool()

    # Get initial file count
    initial_files = test_db.get_all(File)

    # Create request to move within the same folder
    request = MoveFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFileId="01FILEA1D8B6FAEC3BAD26",
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents",  # Same folder as source
        nameConflictBehavior=0,
        name="Document_Renamed.docx",
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify result
    assert isinstance(result, MoveFileOutput)
    assert result.Id is not None
    assert result.Id != "01FILEA1D8B6FAEC3BAD26"
    assert result.Name == "Document_Renamed.docx"

    # Verify files count remains the same
    files_after = test_db.get_all(File)
    assert len(files_after) == len(initial_files)

    # Verify original file is gone
    assert not any(f.Id == "01FILEA1D8B6FAEC3BAD26" for f in files_after)

    # Find the new file
    new_file = next((f for f in files_after if f.Id == result.Id), None)
    assert new_file is not None
    assert new_file.Path == "Shared Documents/Document_Renamed.docx"
    assert new_file.folder_id == "01FOLDER001"  # Same folder as original


@pytest.mark.anyio
async def test_move_file_with_name_conflict_rename(test_db):
    """Test moving a file with name conflict and nameConflictBehavior=1 (rename)."""
    tool = MoveFileTool()

    # Create a file in the destination folder with a conflict name
    conflict_file = File(
        Id="01FILE_CONFLICT",
        ItemId=200,
        Name="Document_Conflict.docx",
        DisplayName="Document Conflict",
        Path="Shared Documents/Reports/Document_Conflict.docx",
        LastModified=datetime.datetime.now().isoformat(),
        Size=5000,
        MediaType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        IsFolder=False,
        ETag="{CONFLICT-ETAG},1",
        FileLocator=None,
        site_id="site1",
        folder_id="01FOLDER002",  # Reports folder
        Content="ConflictContent",
    )
    test_db._store[File].append(conflict_file)

    files_before = test_db.get_all(File)

    # Try to move with nameConflictBehavior=1 (rename)
    request = MoveFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFileId="01FILEA1D8B6FAEC3BAD26",
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Reports",
        nameConflictBehavior=1,  # Rename
        name="Document_Conflict.docx",
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify result
    assert isinstance(result, MoveFileOutput)
    assert result.Id is not None
    assert result.Id != "01FILEA1D8B6FAEC3BAD26"
    # Check that it was renamed
    assert "_copy" in result.Name or "(1)" in result.Name or result.Name != "Document_Conflict.docx"

    # Verify files count remains the same
    files_after = test_db.get_all(File)
    assert len(files_after) == len(files_before)

    # Verify original file is gone
    assert not any(f.Id == "01FILEA1D8B6FAEC3BAD26" for f in files_after)

    # Find the new file
    new_file = next((f for f in files_after if f.Id == result.Id), None)
    assert new_file is not None
    assert new_file.folder_id == "01FOLDER002"  # Reports folder


@pytest.mark.anyio
async def test_move_file_with_name_conflict_replace(test_db):
    """Test moving a file with name conflict and nameConflictBehavior=2 (replace)."""
    tool = MoveFileTool()

    # Create a file in the destination folder to be replaced
    conflict_file = File(
        Id="01FILE_CONFLICT",
        ItemId=200,
        Name="Document_Replace.docx",
        DisplayName="Document Replace",
        Path="Shared Documents/Reports/Document_Replace.docx",
        LastModified=datetime.datetime.now().isoformat(),
        Size=5000,
        MediaType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        IsFolder=False,
        ETag="{CONFLICT-ETAG},1",
        FileLocator=None,
        site_id="site1",
        folder_id="01FOLDER002",  # Reports folder
        Content="ConflictContent",
    )
    test_db._store[File].append(conflict_file)

    # Try to move with nameConflictBehavior=2 (replace)
    request = MoveFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        sourceFileId="01FILEA1D8B6FAEC3BAD26",
        destinationDataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        destinationFolderPath="Shared Documents/Reports",
        nameConflictBehavior=2,  # Replace
        name="Document_Replace.docx",
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify result
    assert isinstance(result, MoveFileOutput)
    assert result.Id is not None
    assert result.Id != "01FILEA1D8B6FAEC3BAD26"
    assert result.Id != "01FILE_CONFLICT"  # Should not be the original conflict file
    assert result.Name == "Document_Replace.docx"

    # Verify original file is gone
    files_after = test_db.get_all(File)
    assert not any(f.Id == "01FILEA1D8B6FAEC3BAD26" for f in files_after)

    # Find the new file
    new_file = next((f for f in files_after if f.Id == result.Id), None)
    assert new_file is not None
    assert new_file.Path == "Shared Documents/Reports/Document_Replace.docx"
    assert new_file.folder_id == "01FOLDER002"  # Reports folder

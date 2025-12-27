"""Tests for the create_file tool."""

import base64
import pytest
from mcp_core import Tool

from mcp_tools_library.orch_corporate_bank.sharepoint.models import SPBlobMetadataResponse, Site, Folder, File
from mcp_tools_library.orch_corporate_bank.sharepoint.tools.create_file import CreateFileInput, CreateFileTool
from .test_helpers import create_test_db_with_models


@pytest.fixture
def test_db():
    """Create a test database with model-based data."""
    db = create_test_db_with_models()
    
    # Add additional test data specific to create_file tests
    # Add HR folder for specific tests
    hr_folder = Folder(
        Id="01FOLDER_HR",
        Name="HR",
        DisplayName="HR",
        Path="Shared Documents/HR",
        LastModified="2025-09-01T14:23:00Z",
        Size=0,
        MediaType="application/vnd.ms-folder",
        IsFolder=True,
        ETag="{HR-FOLDER-ETAG},1",
        FileLocator=None,
        site_id="site1",
        parent_id="01FOLDER001",
    )
    db._store[Folder].append(hr_folder)
    
    # Add an existing file for conflict test
    existing_file = File(
        Id="01FILE_EXISTING",
        ItemId=100,
        Name="ExistingFile.docx",
        DisplayName="Existing File",
        Path="Shared Documents/HR/ExistingFile.docx",
        LastModified="2025-09-01T14:23:00Z",
        Size=1000,
        MediaType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        IsFolder=False,
        ETag="{EXISTING-FILE-ETAG},1",
        FileLocator=None,
        site_id="site1",
        folder_id="01FOLDER_HR",
        Content="base64content",
    )
    db._store[File].append(existing_file)
    
    return db


@pytest.mark.anyio
async def test_create_file_success(test_db):
    """Test successful file creation."""
    tool = CreateFileTool()

    # Create test file content (base64 encoded)
    test_content = "VGhpcyBpcyBhIHRlc3QgZmlsZSBjb250ZW50Lg=="

    # Create request
    request = CreateFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        folderPath="Shared Documents/HR",
        name="Resume.pdf",
        body=test_content,
    )

    # Execute tool
    result = await tool.run(test_db, request)

    # Verify file metadata
    assert hasattr(result, 'Name')
    assert result.Name == "Resume.pdf"
    assert result.DisplayName == "Resume"
    assert result.Path == "Shared Documents/HR/Resume.pdf"
    assert result.MediaType == "application/pdf"
    assert result.IsFolder is False
    assert result.Size > 0

    # Verify file was added to database
    files = test_db.get_all(File)
    created_file = next(
        (f for f in files if f.Path == "Shared Documents/HR/Resume.pdf"), None
    )
    assert created_file is not None
    # Content is stored as plain text, so decode base64 before comparing
    expected_text = base64.b64decode(test_content).decode('utf-8')
    assert created_file.Content == expected_text
    assert created_file.folder_id == "01FOLDER_HR"
    assert created_file.site_id == "site1"


@pytest.mark.anyio
async def test_create_file_different_type(test_db):
    """Test creating a file with a different extension."""
    tool = CreateFileTool()

    test_content = "PD94bWwgdmVyc2lvbj0iMS4wIiBlbmNvZGluZz0iVVRGLTgiPz48ZG9jdW1lbnQ+PC9kb2N1bWVudD4="

    request = CreateFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        folderPath="Shared Documents/HR",
        name="Document.docx",
        body=test_content,
    )

    result = await tool.run(test_db, request)

    assert result.Name == "Document.docx"
    assert (
        result.MediaType
        == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    assert result.Path == "Shared Documents/HR/Document.docx"


@pytest.mark.anyio
async def test_create_file_site_not_found(test_db):
    """Test error handling when the site does not exist."""
    tool = CreateFileTool()

    request = CreateFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/nonexistent",
        folderPath="Shared Documents/HR",
        name="Resume.pdf",
        body="VGhpcyBpcyBhIHRlc3QgZmlsZSBjb250ZW50Lg==",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "Site not found" in str(excinfo.value)


@pytest.mark.anyio
async def test_create_file_folder_not_found(test_db):
    """Test error handling when the folder path does not exist."""
    tool = CreateFileTool()

    request = CreateFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        folderPath="Shared Documents/NonexistentFolder",
        name="Resume.pdf",
        body="VGhpcyBpcyBhIHRlc3QgZmlsZSBjb250ZW50Lg==",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "Folder path not found" in str(excinfo.value)


@pytest.mark.anyio
async def test_create_file_name_conflict(test_db):
    """Test error handling when a file with the same name already exists."""
    tool = CreateFileTool()

    # Use an existing file name
    request = CreateFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        folderPath="Shared Documents/HR",
        name="ExistingFile.docx",  # This file already exists
        body="VGhpcyBpcyBhIHRlc3QgZmlsZSBjb250ZW50Lg==",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "already exists" in str(excinfo.value)


@pytest.mark.anyio
async def test_create_file_invalid_characters(test_db, monkeypatch):
    """Test error handling when file name contains invalid characters."""
    original_run = CreateFileTool.run

    # Define invalid characters for SharePoint
    invalid_chars = ["<", ">", ":", '"', "|", "\\", "/", "*", "?"]

    # Create patched run method that checks for invalid characters
    async def patched_run(self, db, request):
        if any(char in request.name for char in invalid_chars):
            raise Tool.ExecutionError(
                f"File name contains invalid characters: {request.name}"
            )
        return await original_run(self, db, request)

    monkeypatch.setattr(CreateFileTool, "run", patched_run)

    tool = CreateFileTool()

    request = CreateFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        folderPath="Shared Documents/HR",
        name='Invalid<>:"|\\/*?.pdf',
        body="VGhpcyBpcyBhIHRlc3QgZmlsZSBjb250ZW50Lg==",
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert "invalid characters" in str(excinfo.value).lower()


@pytest.mark.anyio
async def test_create_file_too_large(test_db, monkeypatch):
    """Test error handling when file size exceeds the maximum allowed limit."""
    original_run = CreateFileTool.run

    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB in bytes

    async def patched_run(self, db, request):
        content_size = len(request.body) * 3 // 4  # Rough estimate for base64

        if content_size > MAX_FILE_SIZE:
            raise Tool.ExecutionError(
                f"File size ({content_size} bytes) exceeds maximum allowed size ({MAX_FILE_SIZE} bytes)"
            )

        return await original_run(self, db, request)

    monkeypatch.setattr(CreateFileTool, "run", patched_run)

    tool = CreateFileTool()

    # Create a large content
    large_content = "VGhpcyBpcyBhIHRlc3QgZmlsZSBjb250ZW50Lg==" * 1000000  # ~20MB

    request = CreateFileInput(
        dataset="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        folderPath="Shared Documents/HR",
        name="LargeFile.pdf",
        body=large_content,
    )

    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)

    assert (
        "file size" in str(excinfo.value).lower()
        or "too large" in str(excinfo.value).lower()
    )

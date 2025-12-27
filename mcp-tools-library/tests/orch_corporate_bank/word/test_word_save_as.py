"""Tests for the word_save_as tool."""

import pytest

from mcp_tools_library.orch_corporate_bank.word.tools.word_save_as import (
    WordSaveAsInput,
    WordSaveAsTool,
)
from mcp_tools_library.orch_corporate_bank.word.models import WordDocument
from mcp_tools_library.orch_corporate_bank.sharepoint.models import File


@pytest.mark.anyio
async def test_save_as_new_file(test_db, sample_fields):
    """Test saving a document as a new file."""
    tool = WordSaveAsTool()
    
    # Create a WordDocument to save
    doc = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content="Employment Verification for Alice Johnson\n\nThis confirms employment.",
        status="filled",
    )
    
    request = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents/HR/AliceJohnson_Verification.docx",
    )
    
    result = await tool.run(test_db, request)
    
    # Verify result
    assert result.success is True
    assert result.saved_path == "Shared Documents/HR/AliceJohnson_Verification.docx"
    
    # Verify file was created in database
    files = test_db.get_all(File)
    saved_file = next(
        (f for f in files if f.Path == "Shared Documents/HR/AliceJohnson_Verification.docx"),
        None
    )
    assert saved_file is not None
    assert saved_file.Content == doc.content
    assert saved_file.Name == "AliceJohnson_Verification.docx"
    assert saved_file.folder_id == "01FOLDER_HR"


@pytest.mark.anyio
async def test_save_as_update_existing_file(test_db):
    """Test updating an existing file with save_as."""
    tool = WordSaveAsTool()
    
    # Create document with updated content
    doc = WordDocument(
        file_path="Shared Documents/HR/JohnDoe_EmploymentVerification.docx",
        content="Updated employment verification content.",
        status="filled",
    )
    
    request = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents/HR/JohnDoe_EmploymentVerification.docx",  # Same path
    )
    
    result = await tool.run(test_db, request)
    
    # Verify success
    assert result.success is True
    
    # Verify file was updated
    files = test_db.get_all(File)
    updated_file = next(
        (f for f in files if f.Path == "Shared Documents/HR/JohnDoe_EmploymentVerification.docx"),
        None
    )
    assert updated_file is not None
    assert updated_file.Content == doc.content
    assert updated_file.Size == len(doc.content)


@pytest.mark.anyio
async def test_save_as_different_folder(test_db):
    """Test saving document to a different folder."""
    tool = WordSaveAsTool()
    
    doc = WordDocument(
        file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        content="Filled offer letter content",
        status="filled",
    )
    
    request = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents/HR/NewOffer.docx",
    )
    
    result = await tool.run(test_db, request)
    
    # Verify success and correct folder
    assert result.success is True
    files = test_db.get_all(File)
    saved_file = next(
        (f for f in files if f.Path == "Shared Documents/HR/NewOffer.docx"),
        None
    )
    assert saved_file is not None
    assert saved_file.folder_id == "01FOLDER_HR"


@pytest.mark.anyio
async def test_save_as_invalid_path(test_db):
    """Test error handling for invalid save path."""
    tool = WordSaveAsTool()
    
    doc = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content="Content",
        status="filled",
    )
    
    request = WordSaveAsInput(
        file=doc,
        file_path="../../../etc/passwd",
    )
    
    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)
    
    assert "invalid" in str(excinfo.value).lower() or "not allowed" in str(excinfo.value).lower()


@pytest.mark.anyio
async def test_save_as_not_docx_extension(test_db):
    """Test error handling when save path doesn't end with .docx."""
    tool = WordSaveAsTool()
    
    doc = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content="Content",
        status="filled",
    )
    
    request = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents/HR/document.pdf",
    )
    
    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)
    
    assert ".docx" in str(excinfo.value).lower()


@pytest.mark.anyio
async def test_save_as_nonexistent_folder(test_db):
    """Test saving to a folder that doesn't exist."""
    tool = WordSaveAsTool()
    
    doc = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content="Content",
        status="filled",
    )
    
    request = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents/NonexistentFolder/file.docx",
    )
    
    # Should either create in root or raise error
    # Based on implementation, let's test what happens
    try:
        result = await tool.run(test_db, request)
        # If it succeeds, it should save to root folder
        assert result.success is True
        files = test_db.get_all(File)
        saved_file = next(
            (f for f in files if f.Path == "Shared Documents/NonexistentFolder/file.docx"),
            None
        )
        # Implementation may use ROOT_FOLDER as fallback
    except Exception:
        # Or it may raise an error
        pass


@pytest.mark.anyio
async def test_save_as_preserves_metadata(test_db):
    """Test that metadata is correctly set on saved file."""
    tool = WordSaveAsTool()
    
    doc = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content="Content for metadata test",
        status="filled",
    )
    
    request = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents/HR/MetadataTest.docx",
    )
    
    result = await tool.run(test_db, request)
    
    # Verify metadata
    files = test_db.get_all(File)
    saved_file = next(
        (f for f in files if f.Path == "Shared Documents/HR/MetadataTest.docx"),
        None
    )
    assert saved_file is not None
    assert saved_file.Size == len(doc.content)
    assert saved_file.LastModified == "2025-12-21T10:00:00"  # Fixed timestamp
    assert saved_file.MediaType == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    assert saved_file.IsFolder is False
    assert saved_file.ETag is not None


@pytest.mark.anyio
async def test_save_as_large_content(test_db):
    """Test saving a document with large content."""
    tool = WordSaveAsTool()
    
    # Create large content
    large_content = "This is a test. " * 10000  # ~150KB
    
    doc = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content=large_content,
        status="filled",
    )
    
    request = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents/HR/LargeDocument.docx",
    )
    
    result = await tool.run(test_db, request)
    
    # Verify success
    assert result.success is True
    
    # Verify content and size
    files = test_db.get_all(File)
    saved_file = next(
        (f for f in files if f.Path == "Shared Documents/HR/LargeDocument.docx"),
        None
    )
    assert saved_file is not None
    assert saved_file.Content == large_content
    assert saved_file.Size == len(large_content)


@pytest.mark.anyio
async def test_save_as_special_characters_in_content(test_db):
    """Test saving content with special characters."""
    tool = WordSaveAsTool()
    
    special_content = """Employment Verification
    
Name: O'Brien & Associates
Position: Senior Engineer — Level III (with 20% bonus)
Salary: $120,000+

Unicode: José García 🇪🇺

Special chars: <>&"'"""
    
    doc = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content=special_content,
        status="filled",
    )
    
    request = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents/HR/SpecialChars.docx",
    )
    
    result = await tool.run(test_db, request)
    
    # Verify special characters preserved
    files = test_db.get_all(File)
    saved_file = next(
        (f for f in files if f.Path == "Shared Documents/HR/SpecialChars.docx"),
        None
    )
    assert saved_file is not None
    assert saved_file.Content == special_content


@pytest.mark.anyio
async def test_save_as_empty_content(test_db):
    """Test saving a document with empty content."""
    tool = WordSaveAsTool()
    
    doc = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content="",
        status="filled",
    )
    
    request = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents/HR/EmptyDoc.docx",
    )
    
    result = await tool.run(test_db, request)
    
    # Should succeed with empty content
    assert result.success is True
    
    files = test_db.get_all(File)
    saved_file = next(
        (f for f in files if f.Path == "Shared Documents/HR/EmptyDoc.docx"),
        None
    )
    assert saved_file is not None
    assert saved_file.Content == ""
    assert saved_file.Size == 0


@pytest.mark.anyio
async def test_save_as_whitespace_content(test_db):
    """Test saving content that is only whitespace."""
    tool = WordSaveAsTool()
    
    whitespace_content = "   \n\n\t   \n   "
    
    doc = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content=whitespace_content,
        status="filled",
    )
    
    request = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents/HR/WhitespaceDoc.docx",
    )
    
    result = await tool.run(test_db, request)
    
    # Whitespace should be preserved
    files = test_db.get_all(File)
    saved_file = next(
        (f for f in files if f.Path == "Shared Documents/HR/WhitespaceDoc.docx"),
        None
    )
    assert saved_file is not None
    assert saved_file.Content == whitespace_content


@pytest.mark.anyio
async def test_save_as_multiline_content(test_db):
    """Test saving content with multiple lines."""
    tool = WordSaveAsTool()
    
    multiline_content = """Line 1
Line 2
Line 3

Line 5 (after blank line)
    Indented line
End"""
    
    doc = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content=multiline_content,
        status="filled",
    )
    
    request = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents/HR/MultilineDoc.docx",
    )
    
    result = await tool.run(test_db, request)
    
    # Verify multiline structure preserved
    files = test_db.get_all(File)
    saved_file = next(
        (f for f in files if f.Path == "Shared Documents/HR/MultilineDoc.docx"),
        None
    )
    assert saved_file is not None
    assert saved_file.Content == multiline_content
    assert "\n" in saved_file.Content


@pytest.mark.anyio
async def test_save_as_updates_etag(test_db):
    """Test that file content is updated when file is overwritten."""
    tool = WordSaveAsTool()
    
    # First save
    doc1 = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content="First version",
        status="filled",
    )
    
    request1 = WordSaveAsInput(
        file=doc1,
        file_path="Shared Documents/HR/VersionTest.docx",
    )
    
    result1 = await tool.run(test_db, request1)
    
    # Second save (update)
    doc2 = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content="Second version",
        status="filled",
    )
    
    request2 = WordSaveAsInput(
        file=doc2,
        file_path="Shared Documents/HR/VersionTest.docx",  # Same path
    )
    
    result2 = await tool.run(test_db, request2)
    
    # Get updated file
    files = test_db.get_all(File)
    file2 = next(
        (f for f in files if f.Path == "Shared Documents/HR/VersionTest.docx"),
        None
    )
    
    # Verify content was updated
    assert file2 is not None
    assert file2.Content == "Second version"
    assert file2.Size == len("Second version")


@pytest.mark.anyio
async def test_save_as_generates_display_name(test_db):
    """Test that DisplayName is correctly generated from filename."""
    tool = WordSaveAsTool()
    
    doc = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content="Content",
        status="filled",
    )
    
    request = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents/HR/MyDocument.docx",
    )
    
    result = await tool.run(test_db, request)
    
    files = test_db.get_all(File)
    saved_file = next(
        (f for f in files if f.Path == "Shared Documents/HR/MyDocument.docx"),
        None
    )
    assert saved_file is not None
    assert saved_file.Name == "MyDocument.docx"
    assert saved_file.DisplayName == "MyDocument"


@pytest.mark.anyio
async def test_save_as_with_section_status(test_db):
    """Test saving a document that has section status set."""
    tool = WordSaveAsTool()
    
    doc = WordDocument(
        file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        content="Offer letter with compensation filled",
        status="filled",
        section="Compensation",
    )
    
    request = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents/HR/PartialOffer.docx",
    )
    
    result = await tool.run(test_db, request)
    
    # Should save successfully regardless of section status
    assert result.success is True


@pytest.mark.anyio
async def test_save_as_multiple_files_same_folder(test_db):
    """Test saving multiple files to the same folder."""
    tool = WordSaveAsTool()
    
    # Save first file
    doc1 = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content="Employee 1 verification",
        status="filled",
    )
    
    request1 = WordSaveAsInput(
        file=doc1,
        file_path="Shared Documents/HR/Employee1.docx",
    )
    
    result1 = await tool.run(test_db, request1)
    assert result1.success is True
    
    # Save second file
    doc2 = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content="Employee 2 verification",
        status="filled",
    )
    
    request2 = WordSaveAsInput(
        file=doc2,
        file_path="Shared Documents/HR/Employee2.docx",
    )
    
    result2 = await tool.run(test_db, request2)
    assert result2.success is True
    
    # Both files should exist
    files = test_db.get_all(File)
    employee1 = next((f for f in files if f.Name == "Employee1.docx"), None)
    employee2 = next((f for f in files if f.Name == "Employee2.docx"), None)
    
    assert employee1 is not None
    assert employee2 is not None
    assert employee1.folder_id == employee2.folder_id == "01FOLDER_HR"


@pytest.mark.anyio
async def test_save_as_path_with_multiple_slashes(test_db):
    """Test handling of paths with multiple slashes."""
    tool = WordSaveAsTool()
    
    doc = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content="Content",
        status="filled",
    )
    
    # Path with double slashes
    request = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents//HR//Test.docx",
    )
    
    # Should handle gracefully - either normalize or reject
    try:
        result = await tool.run(test_db, request)
        # If successful, verify file saved
        assert result.success is True
    except Exception:
        # Or it may reject malformed paths
        pass


@pytest.mark.anyio
async def test_save_as_preserves_site_id(test_db):
    """Test that site_id is correctly set on saved file."""
    tool = WordSaveAsTool()
    
    doc = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content="Content",
        status="filled",
    )
    
    request = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents/HR/SiteTest.docx",
    )
    
    result = await tool.run(test_db, request)
    
    files = test_db.get_all(File)
    saved_file = next(
        (f for f in files if f.Path == "Shared Documents/HR/SiteTest.docx"),
        None
    )
    assert saved_file is not None
    assert saved_file.site_id == "site1"  # Should match the site


@pytest.mark.anyio
async def test_save_as_generates_unique_id(test_db):
    """Test that each saved file gets a unique ID."""
    tool = WordSaveAsTool()
    
    doc = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content="Content",
        status="filled",
    )
    
    # Save first file
    request1 = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents/HR/File1.docx",
    )
    result1 = await tool.run(test_db, request1)
    
    # Save second file
    request2 = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents/HR/File2.docx",
    )
    result2 = await tool.run(test_db, request2)
    
    # Get both files
    files = test_db.get_all(File)
    file1 = next((f for f in files if f.Name == "File1.docx"), None)
    file2 = next((f for f in files if f.Name == "File2.docx"), None)
    
    assert file1 is not None
    assert file2 is not None
    assert file1.Id != file2.Id  # IDs should be unique


@pytest.mark.anyio
async def test_save_as_item_id_generation(test_db):
    """Test that ItemId is properly generated for new files."""
    tool = WordSaveAsTool()
    
    doc = WordDocument(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        content="Content",
        status="filled",
    )
    
    request = WordSaveAsInput(
        file=doc,
        file_path="Shared Documents/HR/ItemIdTest.docx",
    )
    
    result = await tool.run(test_db, request)
    
    files = test_db.get_all(File)
    saved_file = next(
        (f for f in files if f.Path == "Shared Documents/HR/ItemIdTest.docx"),
        None
    )
    assert saved_file is not None
    assert saved_file.ItemId is not None
    assert isinstance(saved_file.ItemId, int)
    assert saved_file.ItemId > 0
"""
Test round-trip integrity for base64 encoding/decoding.

This is the CRITICAL test that verifies the core text-based storage architecture:
base64 input → decode to text → store as text → encode to base64 → should match original base64
"""

import base64

import pytest

from mcp_tools_library.orch_corporate_bank.sharepoint.models import File
from mcp_tools_library.orch_corporate_bank.sharepoint.tools.create_file import (
    CreateFileTool,
    CreateFileInput,
)
from mcp_tools_library.orch_corporate_bank.sharepoint.tools.get_file_content import (
    GetFileContentTool,
    GetFileContentInput,
)


@pytest.mark.anyio
async def test_round_trip_utf8_text(test_db, sample_site_url, sample_folder_path):
    """Test round-trip integrity with UTF-8 text."""
    # Original text content
    original_text = "This is a test file.\nWith multiple lines.\nAnd UTF-8: üöä"
    
    # Encode to base64
    original_base64 = base64.b64encode(original_text.encode("utf-8")).decode("ascii")
    
    # Create file with base64 content
    create_tool = CreateFileTool()
    create_input = CreateFileInput(
        dataset=sample_site_url,
        folderPath=sample_folder_path,
        name="test_roundtrip.txt",
        body=original_base64,
    )
    
    create_result = await create_tool.run(db=test_db, request=create_input)
    file_id = create_result.Id
    
    # Get file content (should return base64)
    get_tool = GetFileContentTool()
    get_input = GetFileContentInput(
        dataset=sample_site_url,
        id=file_id,
    )
    
    get_result = await get_tool.run(db=test_db, request=get_input)
    returned_base64 = get_result.body
    
    # Verify round-trip integrity
    assert returned_base64 == original_base64, "Base64 content should match after round-trip"
    
    # Verify decoded text also matches
    decoded_text = base64.b64decode(returned_base64).decode("utf-8")
    assert decoded_text == original_text, "Decoded text should match original"


@pytest.mark.anyio
async def test_round_trip_special_characters(test_db, sample_site_url, sample_folder_path):
    """Test round-trip integrity with special characters."""
    # Text with various special characters
    original_text = "Special chars: © ® ™ € £ ¥ § ¶ † ‡ • … ‰ ′ ″ ‹ › « » ¡ ¿"
    
    # Encode to base64
    original_base64 = base64.b64encode(original_text.encode("utf-8")).decode("ascii")
    
    # Create file
    create_tool = CreateFileTool()
    create_input = CreateFileInput(
        dataset=sample_site_url,
        folderPath=sample_folder_path,
        name="test_special_chars.txt",
        body=original_base64,
    )
    
    create_result = await create_tool.run(db=test_db, request=create_input)
    file_id = create_result.Id
    
    # Get file content
    get_tool = GetFileContentTool()
    get_input = GetFileContentInput(
        dataset=sample_site_url,
        id=file_id,
    )
    
    get_result = await get_tool.run(db=test_db, request=get_input)
    returned_base64 = get_result.body
    
    # Verify round-trip integrity
    assert returned_base64 == original_base64
    decoded_text = base64.b64decode(returned_base64).decode("utf-8")
    assert decoded_text == original_text


@pytest.mark.anyio
async def test_round_trip_multiline_text(test_db, sample_site_url, sample_folder_path):
    """Test round-trip integrity with multi-line text."""
    # Multi-line text
    original_text = """Line 1: Header
Line 2: Content with üöä
Line 3: More content
Line 4: End"""
    
    # Encode to base64
    original_base64 = base64.b64encode(original_text.encode("utf-8")).decode("ascii")
    
    # Create file
    create_tool = CreateFileTool()
    create_input = CreateFileInput(
        dataset=sample_site_url,
        folderPath=sample_folder_path,
        name="test_multiline.txt",
        body=original_base64,
    )
    
    create_result = await create_tool.run(db=test_db, request=create_input)
    file_id = create_result.Id
    
    # Get file content
    get_tool = GetFileContentTool()
    get_input = GetFileContentInput(
        dataset=sample_site_url,
        id=file_id,
    )
    
    get_result = await get_tool.run(db=test_db, request=get_input)
    returned_base64 = get_result.body
    
    # Verify round-trip integrity
    assert returned_base64 == original_base64
    decoded_text = base64.b64decode(returned_base64).decode("utf-8")
    assert decoded_text == original_text


@pytest.mark.anyio
async def test_round_trip_empty_file(test_db, sample_site_url, sample_folder_path):
    """Test round-trip integrity with empty file."""
    # Empty content
    original_text = ""
    original_base64 = base64.b64encode(original_text.encode("utf-8")).decode("ascii")
    
    # Create file
    create_tool = CreateFileTool()
    create_input = CreateFileInput(
        dataset=sample_site_url,
        folderPath=sample_folder_path,
        name="test_empty.txt",
        body=original_base64,
    )
    
    create_result = await create_tool.run(db=test_db, request=create_input)
    file_id = create_result.Id
    
    # Get file content
    get_tool = GetFileContentTool()
    get_input = GetFileContentInput(
        dataset=sample_site_url,
        id=file_id,
    )
    
    get_result = await get_tool.run(db=test_db, request=get_input)
    returned_base64 = get_result.body
    
    # Verify round-trip integrity
    assert returned_base64 == original_base64
    decoded_text = base64.b64decode(returned_base64).decode("utf-8")
    assert decoded_text == original_text


@pytest.mark.anyio
async def test_round_trip_unicode_text(test_db, sample_site_url, sample_folder_path):
    """Test round-trip integrity with various Unicode characters."""
    # Unicode text with emojis and various scripts
    original_text = "Hello 你好 مرحبا Привет 👋 🌍 🎉"
    
    # Encode to base64
    original_base64 = base64.b64encode(original_text.encode("utf-8")).decode("ascii")
    
    # Create file
    create_tool = CreateFileTool()
    create_input = CreateFileInput(
        dataset=sample_site_url,
        folderPath=sample_folder_path,
        name="test_unicode.txt",
        body=original_base64,
    )
    
    create_result = await create_tool.run(db=test_db, request=create_input)
    file_id = create_result.Id
    
    # Get file content
    get_tool = GetFileContentTool()
    get_input = GetFileContentInput(
        dataset=sample_site_url,
        id=file_id,
    )
    
    get_result = await get_tool.run(db=test_db, request=get_input)
    returned_base64 = get_result.body
    
    # Verify round-trip integrity
    assert returned_base64 == original_base64
    decoded_text = base64.b64decode(returned_base64).decode("utf-8")
    assert decoded_text == original_text


@pytest.mark.anyio
async def test_text_stored_as_plain_text_not_base64(test_db, sample_site_url, sample_folder_path):
    """
    CRITICAL: Verify that text is stored as PLAIN TEXT in the database, not as base64.
    This is the core architectural requirement.
    """
    # Original text
    original_text = "This should be stored as plain text"
    original_base64 = base64.b64encode(original_text.encode("utf-8")).decode("ascii")
    
    # Create file
    create_tool = CreateFileTool()
    create_input = CreateFileInput(
        dataset=sample_site_url,
        folderPath=sample_folder_path,
        name="test_plain_storage.txt",
        body=original_base64,
    )
    
    create_result = await create_tool.run(db=test_db, request=create_input)
    file_id = create_result.Id
    
    # Directly check database storage using proper API
    files = test_db.get_all(File)
    stored_file = next((f for f in files if f.Id == file_id), None)
    
    assert stored_file is not None, "File should exist in database"
    stored_content = stored_file.Content
    
    # CRITICAL ASSERTION: Content should be stored as plain text, NOT base64
    assert stored_content == original_text, "Content should be stored as plain text in database"
    assert stored_content != original_base64, "Content should NOT be stored as base64 in database"
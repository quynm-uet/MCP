"""Tests for encode_text_to_base64 tool."""

import pytest
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.internal_retail.file_converting.tools.encode_text_to_base64 import (
    EncodeTextToBase64Tool,
)


class TestEncodeTextToBase64:
    """Test cases for encode_text_to_base64 tool."""

    @pytest.fixture
    def mock_db(self, tmp_path):
        """Create a mock database (not used in this tool but required by interface)."""
        db_dir = tmp_path / "db"
        db_dir.mkdir()
        return InMemoryDatabase(str(db_dir))

    @pytest.fixture
    def encode_tool(self):
        """Create an instance of the encode tool."""
        return EncodeTextToBase64Tool()

    @pytest.mark.anyio
    async def test_encode_simple_text(self, encode_tool, mock_db):
        """Test encoding a simple text message."""
        # Arrange
        request_data = {
            "text_content": "Hello, World!"
        }

        # Act
        result = await encode_tool.run_with_validation(mock_db, request_data)

        # Assert
        assert result["encoded_content"] == "SGVsbG8sIFdvcmxkIQ=="
        assert result["original_size_bytes"] == 13
        assert result["encoded_size_bytes"] > 0

    @pytest.mark.anyio
    async def test_encode_multiline_text(self, encode_tool, mock_db):
        """Test encoding multiline text content."""
        # Arrange
        request_data = {
            "text_content": "Line 1\nLine 2\nLine 3"
        }

        # Act
        result = await encode_tool.run_with_validation(mock_db, request_data)

        # Assert
        # Verify we can decode it back
        import base64
        decoded = base64.b64decode(result["encoded_content"]).decode('utf-8')
        assert decoded == "Line 1\nLine 2\nLine 3"

    @pytest.mark.anyio
    async def test_encode_special_characters(self, encode_tool, mock_db):
        """Test encoding text with special characters."""
        # Arrange
        request_data = {
            "text_content": "Special chars: !@#$%^&*()_+-={}[]|\\:\";<>?,./~`"
        }

        # Act
        result = await encode_tool.run_with_validation(mock_db, request_data)

        # Assert
        # Verify we can decode it back
        import base64
        decoded = base64.b64decode(result["encoded_content"]).decode('utf-8')
        assert decoded == request_data["text_content"]

    @pytest.mark.anyio
    async def test_encode_unicode_text(self, encode_tool, mock_db):
        """Test encoding text with Unicode characters."""
        # Arrange
        request_data = {
            "text_content": "Unicode: 日本語 中文 한국어 Русский العربية"
        }

        # Act
        result = await encode_tool.run_with_validation(mock_db, request_data)

        # Assert
        # Verify we can decode it back
        import base64
        decoded = base64.b64decode(result["encoded_content"]).decode('utf-8')
        assert decoded == request_data["text_content"]

    @pytest.mark.anyio
    async def test_encode_empty_content_error(self, encode_tool, mock_db):
        """Test that empty content raises an error."""
        # Arrange
        request_data = {
            "text_content": ""
        }

        # Act & Assert
        with pytest.raises(encode_tool.ExecutionError, match="cannot be empty"):
            await encode_tool.run_with_validation(mock_db, request_data)

    @pytest.mark.anyio
    async def test_encode_large_text(self, encode_tool, mock_db):
        """Test encoding a large text content."""
        # Arrange
        request_data = {
            "text_content": "A" * 10000  # 10KB of text
        }

        # Act
        result = await encode_tool.run_with_validation(mock_db, request_data)

        # Assert
        # Verify we can decode it back
        import base64
        decoded = base64.b64decode(result["encoded_content"]).decode('utf-8')
        assert decoded == request_data["text_content"]
        assert result["original_size_bytes"] == 10000

    @pytest.mark.anyio
    async def test_encode_json_content(self, encode_tool, mock_db):
        """Test encoding JSON content."""
        # Arrange
        request_data = {
            "text_content": '{"name": "test", "value": 123, "nested": {"key": "data"}}'
        }

        # Act
        result = await encode_tool.run_with_validation(mock_db, request_data)

        # Assert
        # Verify we can decode it back
        import base64
        decoded = base64.b64decode(result["encoded_content"]).decode('utf-8')
        assert decoded == request_data["text_content"]

    @pytest.mark.anyio
    async def test_encode_decode_round_trip(self, encode_tool, mock_db):
        """Test that encoding and decoding produces the original text."""
        # Arrange
        from mcp_tools_library.internal_retail.file_converting.tools.decode_base64_to_text import (
            DecodeBase64ToTextTool,
        )
        decode_tool = DecodeBase64ToTextTool()
        
        original_text = "This is a test message for round-trip verification!"
        encode_request = {
            "text_content": original_text
        }

        # Act - Encode
        encode_result = await encode_tool.run_with_validation(mock_db, encode_request)
        
        # Act - Decode
        decode_request = {
            "encoded_content": encode_result["encoded_content"]
        }
        decode_result = await decode_tool.run_with_validation(mock_db, decode_request)

        # Assert
        assert decode_result["decoded_text"] == original_text

    @pytest.mark.anyio
    async def test_size_information(self, encode_tool, mock_db):
        """Test that size information is correctly calculated."""
        # Arrange
        request_data = {
            "text_content": "Test message for size calculation"
        }

        # Act
        result = await encode_tool.run_with_validation(mock_db, request_data)

        # Assert
        assert result["original_size_bytes"] == len(request_data["text_content"].encode('utf-8'))
        assert result["encoded_size_bytes"] == len(result["encoded_content"].encode('utf-8'))
        # Base64 encoding increases size by ~33%
        assert result["encoded_size_bytes"] > result["original_size_bytes"]

    @pytest.mark.anyio
    async def test_tool_properties(self, encode_tool):
        """Test tool properties are correctly set."""
        # Assert
        assert encode_tool.name == "encode_text_to_base64"
        assert "SharePoint" in encode_tool.description
        assert "base64" in encode_tool.description.lower()
        assert encode_tool.request_model is not None
        assert encode_tool.output_model is not None

    @pytest.mark.anyio
    async def test_encode_whitespace_preservation(self, encode_tool, mock_db):
        """Test that whitespace is preserved during encoding."""
        # Arrange
        request_data = {
            "text_content": "  Leading and trailing spaces  \n\tTabs and newlines\t\n  "
        }

        # Act
        result = await encode_tool.run_with_validation(mock_db, request_data)

        # Assert
        # Verify we can decode it back with exact whitespace
        import base64
        decoded = base64.b64decode(result["encoded_content"]).decode('utf-8')
        assert decoded == request_data["text_content"]

    @pytest.mark.anyio
    async def test_encode_markdown_content(self, encode_tool, mock_db):
        """Test encoding markdown content (common in SharePoint documents)."""
        # Arrange
        request_data = {
            "text_content": """# Header 1
## Header 2

This is a paragraph with **bold** and *italic* text.

- List item 1
- List item 2

[Link](https://example.com)
"""
        }

        # Act
        result = await encode_tool.run_with_validation(mock_db, request_data)

        # Assert
        # Verify we can decode it back
        import base64
        decoded = base64.b64decode(result["encoded_content"]).decode('utf-8')
        assert decoded == request_data["text_content"]
        assert "# Header 1" in decoded
        assert "[Link](https://example.com)" in decoded


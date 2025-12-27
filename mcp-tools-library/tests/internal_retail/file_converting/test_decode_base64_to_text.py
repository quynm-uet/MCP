"""Tests for decode_base64_to_text tool."""

import pytest
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.internal_retail.file_converting.tools.decode_base64_to_text import (
    DecodeBase64ToTextTool,
)


class TestDecodeBase64ToText:
    """Test cases for decode_base64_to_text tool."""

    @pytest.fixture
    def mock_db(self, tmp_path):
        """Create a mock database (not used in this tool but required by interface)."""
        db_dir = tmp_path / "db"
        db_dir.mkdir()
        return InMemoryDatabase(str(db_dir))

    @pytest.fixture
    def decode_tool(self):
        """Create an instance of the decode tool."""
        return DecodeBase64ToTextTool()

    @pytest.mark.anyio
    async def test_decode_simple_text(self, decode_tool, mock_db):
        """Test decoding a simple text message."""
        # Arrange
        # "Hello, World!" in base64
        request_data = {
            "encoded_content": "SGVsbG8sIFdvcmxkIQ=="
        }

        # Act
        result = await decode_tool.run_with_validation(mock_db, request_data)

        # Assert
        assert result["decoded_text"] == "Hello, World!"
        assert result["decoded_size_bytes"] == 13
        assert result["original_size_bytes"] > 0

    @pytest.mark.anyio
    async def test_decode_multiline_text(self, decode_tool, mock_db):
        """Test decoding multiline text content."""
        # Arrange
        original_text = "Line 1\nLine 2\nLine 3"
        import base64
        encoded = base64.b64encode(original_text.encode('utf-8')).decode('ascii')
        
        request_data = {
            "encoded_content": encoded
        }

        # Act
        result = await decode_tool.run_with_validation(mock_db, request_data)

        # Assert
        assert result["decoded_text"] == original_text
        assert "Line 1" in result["decoded_text"]
        assert "Line 3" in result["decoded_text"]

    @pytest.mark.anyio
    async def test_decode_special_characters(self, decode_tool, mock_db):
        """Test decoding text with special characters."""
        # Arrange
        original_text = "Special chars: !@#$%^&*()_+-={}[]|\\:\";<>?,./~`"
        import base64
        encoded = base64.b64encode(original_text.encode('utf-8')).decode('ascii')
        
        request_data = {
            "encoded_content": encoded
        }

        # Act
        result = await decode_tool.run_with_validation(mock_db, request_data)

        # Assert
        assert result["decoded_text"] == original_text

    @pytest.mark.anyio
    async def test_decode_unicode_text(self, decode_tool, mock_db):
        """Test decoding text with Unicode characters."""
        # Arrange
        original_text = "Unicode: 日本語 中文 한국어 Русский العربية"
        import base64
        encoded = base64.b64encode(original_text.encode('utf-8')).decode('ascii')
        
        request_data = {
            "encoded_content": encoded
        }

        # Act
        result = await decode_tool.run_with_validation(mock_db, request_data)

        # Assert
        assert result["decoded_text"] == original_text

    @pytest.mark.anyio
    async def test_decode_empty_content_error(self, decode_tool, mock_db):
        """Test that empty content raises an error."""
        # Arrange
        request_data = {
            "encoded_content": ""
        }

        # Act & Assert
        with pytest.raises(decode_tool.ExecutionError, match="cannot be empty"):
            await decode_tool.run_with_validation(mock_db, request_data)

    @pytest.mark.anyio
    async def test_decode_binary_content_fallback(self, decode_tool, mock_db):
        """Test that binary content that cannot be decoded as UTF-8 falls back to latin-1."""
        # Arrange
        # Create binary data with bytes that are not valid UTF-8
        import base64
        binary_data = bytes([0xFF, 0xFE, 0xFD, 0xFC, 0xFB, 0xFA])
        encoded = base64.b64encode(binary_data).decode('ascii')
        
        request_data = {
            "encoded_content": encoded
        }

        # Act
        result = await decode_tool.run_with_validation(mock_db, request_data)

        # Assert - should succeed with latin-1 fallback
        assert result["decoded_text"] is not None
        assert result["decoded_size_bytes"] == 6

    @pytest.mark.anyio
    async def test_decode_large_text(self, decode_tool, mock_db):
        """Test decoding a large text content."""
        # Arrange
        original_text = "A" * 10000  # 10KB of text
        import base64
        encoded = base64.b64encode(original_text.encode('utf-8')).decode('ascii')
        
        request_data = {
            "encoded_content": encoded
        }

        # Act
        result = await decode_tool.run_with_validation(mock_db, request_data)

        # Assert
        assert result["decoded_text"] == original_text
        assert result["decoded_size_bytes"] == 10000

    @pytest.mark.anyio
    async def test_decode_json_content(self, decode_tool, mock_db):
        """Test decoding JSON content."""
        # Arrange
        original_text = '{"name": "test", "value": 123, "nested": {"key": "data"}}'
        import base64
        encoded = base64.b64encode(original_text.encode('utf-8')).decode('ascii')
        
        request_data = {
            "encoded_content": encoded
        }

        # Act
        result = await decode_tool.run_with_validation(mock_db, request_data)

        # Assert
        assert result["decoded_text"] == original_text
        import json
        # Verify it's valid JSON
        json.loads(result["decoded_text"])

    @pytest.mark.anyio
    async def test_size_information(self, decode_tool, mock_db):
        """Test that size information is correctly calculated."""
        # Arrange
        original_text = "Test message for size calculation"
        import base64
        encoded = base64.b64encode(original_text.encode('utf-8')).decode('ascii')
        
        request_data = {
            "encoded_content": encoded
        }

        # Act
        result = await decode_tool.run_with_validation(mock_db, request_data)

        # Assert
        assert result["original_size_bytes"] == len(encoded.encode('utf-8'))
        assert result["decoded_size_bytes"] == len(original_text.encode('utf-8'))
        # Base64 encoding increases size by ~33%
        assert result["original_size_bytes"] > result["decoded_size_bytes"]

    @pytest.mark.anyio
    async def test_tool_properties(self, decode_tool):
        """Test tool properties are correctly set."""
        # Assert
        assert decode_tool.name == "decode_base64_to_text"
        assert "SharePoint" in decode_tool.description
        assert "base64" in decode_tool.description.lower()
        assert decode_tool.request_model is not None
        assert decode_tool.output_model is not None


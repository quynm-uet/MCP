"""Tests for ASPX create_item tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.aspx.tools.create_item import (
    AspxCreateItemTool,
    AspxCreateItemInput,
)
from mcp_tools_library.orch_corporate_bank.aspx.db_operations import (
    get_aspx_page_by_path,
)
from mcp_tools_library.orch_corporate_bank.aspx.utils import decode_base64_content


@pytest.mark.anyio
class TestAspxCreateItem:
    """Test suite for aspx_create_item tool."""

    @pytest.fixture
    def tool(self):
        """Create an instance of AspxCreateItemTool."""
        return AspxCreateItemTool()

    @pytest.mark.anyio
    async def test_create_item_append_bottom(self, tool, db, sample_regulatory_update):
        """Test appending content to the bottom of an ASPX page."""
        # Arrange
        request = AspxCreateItemInput(
            file_path="/Risk and Compliance/Regulatory Updates.aspx",
            position="bottom",
            content=sample_regulatory_update,
        )

        # Act
        result = await tool.run(db, request)

        # Assert
        assert result.success is True
        assert result.file_path == "/Risk and Compliance/Regulatory Updates.aspx"

        # Verify content was appended
        updated_file = get_aspx_page_by_path(
            db, "/Risk and Compliance/Regulatory Updates.aspx"
        )
        assert updated_file is not None
        decoded_content = decode_base64_content(updated_file.Content)
        assert "Existing regulatory information" in decoded_content
        assert "FCA KYC REFRESH REQUIREMENTS" in decoded_content
        assert decoded_content.index("Existing") < decoded_content.index("FCA")

    @pytest.mark.anyio
    async def test_create_item_prepend_top(self, tool, db, sample_regulatory_update):
        """Test prepending content to the top of an ASPX page."""
        # Arrange
        request = AspxCreateItemInput(
            file_path="/Risk and Compliance/Regulatory Updates.aspx",
            position="top",
            content=sample_regulatory_update,
        )

        # Act
        result = await tool.run(db, request)

        # Assert
        assert result.success is True

        # Verify content was prepended
        updated_file = get_aspx_page_by_path(
            db, "/Risk and Compliance/Regulatory Updates.aspx"
        )
        assert updated_file is not None
        decoded_content = decode_base64_content(updated_file.Content)
        assert "FCA KYC REFRESH REQUIREMENTS" in decoded_content
        assert "Existing regulatory information" in decoded_content
        # New content should come before existing
        assert decoded_content.index("FCA") < decoded_content.index("Existing")

    @pytest.mark.anyio
    async def test_create_item_replace_content(self, tool, db):
        """Test replacing entire content of an ASPX page."""
        # Arrange
        new_content = "# New Page Content\n\nThis replaces everything.\n"
        request = AspxCreateItemInput(
            file_path="/Risk and Compliance/Regulatory Updates.aspx",
            position="replace",
            content=new_content,
        )

        # Act
        result = await tool.run(db, request)

        # Assert
        assert result.success is True

        # Verify content was replaced
        updated_file = get_aspx_page_by_path(
            db, "/Risk and Compliance/Regulatory Updates.aspx"
        )
        assert updated_file is not None
        decoded_content = decode_base64_content(updated_file.Content)
        assert decoded_content == new_content
        assert "Existing regulatory information" not in decoded_content

    @pytest.mark.anyio
    async def test_create_item_empty_initial_content(self, tool, db):
        """Test adding content to a page with empty initial content."""
        # Arrange
        content = "# First Content\n\nThis is the first entry.\n"
        request = AspxCreateItemInput(
            file_path="/RM Policies & Guides/Corporate Banking Tariff 2025.aspx",
            position="bottom",
            content=content,
        )

        # Act
        result = await tool.run(db, request)

        # Assert
        assert result.success is True

        # Verify content was added
        updated_file = get_aspx_page_by_path(
            db, "/RM Policies & Guides/Corporate Banking Tariff 2025.aspx"
        )
        assert updated_file is not None
        decoded_content = decode_base64_content(updated_file.Content)
        assert decoded_content == content

    @pytest.mark.anyio
    async def test_create_item_nonexistent_page(self, tool, db):
        """Test error handling when page doesn't exist."""
        # Arrange
        request = AspxCreateItemInput(
            file_path="/Nonexistent/Page.aspx",
            position="bottom",
            content="Some content",
        )

        # Act & Assert
        with pytest.raises(Exception) as exc_info:
            await tool.run(db, request)
        assert "not found" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_create_item_invalid_position(self, tool, db):
        """Test error handling for invalid position parameter."""
        # Arrange
        request = AspxCreateItemInput(
            file_path="/Risk and Compliance/Regulatory Updates.aspx",
            position="middle",  # Invalid position
            content="Some content",
        )

        # Act & Assert
        with pytest.raises(Exception) as exc_info:
            await tool.run(db, request)
        assert "invalid position" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_create_item_default_position(self, tool, db):
        """Test that default position is 'bottom'."""
        # Arrange
        content = "\nNew entry at bottom.\n"
        request = AspxCreateItemInput(
            file_path="/Risk and Compliance/Regulatory Updates.aspx",
            # position not specified, should default to "bottom"
            content=content,
        )

        # Act
        result = await tool.run(db, request)

        # Assert
        assert result.success is True

        # Verify content was appended (not prepended)
        updated_file = get_aspx_page_by_path(
            db, "/Risk and Compliance/Regulatory Updates.aspx"
        )
        assert updated_file is not None
        decoded_content = decode_base64_content(updated_file.Content)
        assert decoded_content.endswith(content)

    @pytest.mark.anyio
    async def test_create_item_preserves_newlines(self, tool, db):
        """Test that newlines in content are preserved."""
        # Arrange
        content_with_newlines = "Line 1\nLine 2\n\nLine 4\n"
        request = AspxCreateItemInput(
            file_path="/Risk and Compliance/Regulatory Updates.aspx",
            position="bottom",
            content=content_with_newlines,
        )

        # Act
        result = await tool.run(db, request)

        # Assert
        assert result.success is True

        # Verify newlines are preserved
        updated_file = get_aspx_page_by_path(
            db, "/Risk and Compliance/Regulatory Updates.aspx"
        )
        decoded_content = decode_base64_content(updated_file.Content)
        assert content_with_newlines in decoded_content

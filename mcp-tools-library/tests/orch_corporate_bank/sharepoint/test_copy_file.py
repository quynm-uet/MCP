"""Tests for the copy_file tool."""

import pytest
from mcp_core import InMemoryDatabase

from mcp_tools_library.orch_corporate_bank.sharepoint.tools.copy_file import CopyFileTool


class TestCopyFileTool:
    """Test cases for CopyFileTool"""

    @pytest.fixture
    def mock_db(self, tmp_path):
        """Create a mock database for testing"""
        db_dir = tmp_path / "db"
        db_dir.mkdir()
        return InMemoryDatabase(str(db_dir))

    @pytest.fixture
    def copy_file_tool(self):
        """Create an instance of CopyFileTool"""
        return CopyFileTool()

    @pytest.mark.anyio
    async def test_copy_file_success(self, copy_file_tool, mock_db):
        """Test successful file copying"""
        # Arrange
        request_data = {
            "dataset": "https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
            "sourceFileId": "01FILE001",
            "destinationDataset": "https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
            "destinationFolderPath": "Shared Documents/Archive",
            "nameConflictBehavior": 1,
            "name": "Document_Copy.docx"
        }

        # Act
        result = await copy_file_tool.run_with_validation(mock_db, request_data)

        # Assert
        assert result["Id"] == "COPY_01FILE001"
        assert result["Name"] == "Document_Copy.docx"
        assert result["Path"] == "Shared Documents/Archive/Document_Copy.docx"
        assert result["Size"] == 1048576
        assert result["MediaType"] == "application/pdf"
        assert result["IsFolder"] is False
        assert result["ETag"] is not None


    @pytest.mark.anyio
    async def test_copy_file_missing_required_fields(self, copy_file_tool, mock_db):
        """Test copying a file with missing required fields"""
        # Arrange
        invalid_request_data = {
            "dataset": "https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
            # Missing sourceFileId
            "destinationDataset": "https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
            "destinationFolderPath": "Shared Documents/Archive",
            "nameConflictBehavior": 1
        }

        # Act & Assert
        with pytest.raises(copy_file_tool.ExecutionError, match="Input validation failed"):
            await copy_file_tool.run_with_validation(mock_db, invalid_request_data)

    @pytest.mark.anyio
    async def test_copy_file_invalid_data_type(self, copy_file_tool, mock_db):
        """Test copying a file with invalid data type"""
        # Arrange
        invalid_request_data = {
            "dataset": "https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
            "sourceFileId": 12345,  # Invalid type, should be string
            "destinationDataset": "https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
            "destinationFolderPath": "Shared Documents/Archive",
            "nameConflictBehavior": 1
        }

        # Act & Assert
        with pytest.raises(copy_file_tool.ExecutionError, match="Input validation failed"):
            await copy_file_tool.run_with_validation(mock_db, invalid_request_data)

    @pytest.mark.anyio
    async def test_copy_file_source_not_found(self, copy_file_tool, mock_db):
        """Test error handling when source file ID is empty"""
        # Arrange
        request_data = {
            "dataset": "https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
            "sourceFileId": "",  # Empty source file ID
            "destinationDataset": "https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
            "destinationFolderPath": "Shared Documents/Archive",
            "nameConflictBehavior": 1,
            "name": "Document_Copy.docx"
        }

        # Act & Assert
        with pytest.raises(copy_file_tool.ExecutionError, match="Source file ID is required"):
            await copy_file_tool.run_with_validation(mock_db, request_data)

"""Test for the get_row tool."""

import pytest
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.internal_retail.excel.models import SensitivityLabelMetadata, TableMetadata, TableRowData
from mcp_tools_library.internal_retail.excel.tools.get_row import GetRowTool


class TestGetRow:
    @pytest.fixture
    def test_db(self):
        """Create a test database."""
        # Create an in-memory database for testing (not using files)
        return InMemoryDatabase.__new__(InMemoryDatabase)

    @pytest.fixture
    def setup_test_db(self, test_db):
        """Set up the test database with initial data."""
        # Initialize the database with model classes
        test_db._stem_to_model_cls = {"table_metadata": TableMetadata, "table_row_data": TableRowData}
        test_db._model_cls_to_stem = {TableMetadata: "table_metadata", TableRowData: "table_row_data"}
        test_db._store = {TableMetadata: [], TableRowData: []}

        # Create test table metadata
        table1 = TableMetadata(
            id="TABLE-000000",
            name="Table1",
            title="Sales Data",
            x_ms_permission="readwrite",
            x_ms_capabilities={
                "sort_restrictions": {"sortable": True, "unsortable_properties": [], "ascending_only_properties": []},
                "filter_restrictions": {"filterable": True, "non_filterable_properties": [], "required_properties": []},
                "select_restrictions": {"selectable": True},
                "is_only_server_pagable": False,
                "filter_function_support": [],
                "server_paging_options": [],
            },
            table_schema={},
            referenced_entities={},
            web_url="",
            location="me",
            document_library="Documents",
            file="file.xlsx",
        )

        # Add the table to the database
        test_db._store[TableMetadata].append(table1)

        # Create row data for Table1
        table1_rows = [
            {"ID": "001", "Name": "John Doe", "Amount": "100.00", "ExtraColumn": "Extra Value"},
            {"ID": "002", "Name": "Jane Smith", "Amount": "200.00"},
            {"ID": "003", "Name": "Bob Johnson", "Amount": "300.00"},
        ]

        # Add the row data to the database
        table_row_data = TableRowData(table_id="TABLE-000000", table_name="Table1", rows=table1_rows)
        test_db._store[TableRowData].append(table_row_data)

        # Add some sensitivity label data for testing
        test_db._stem_to_model_cls["sensitivity_label_metadata"] = SensitivityLabelMetadata
        test_db._model_cls_to_stem[SensitivityLabelMetadata] = "sensitivity_label_metadata"
        test_db._store[SensitivityLabelMetadata] = []

        # Create test sensitivity labels
        label1 = SensitivityLabelMetadata(
            sensitivity_label_id="LABEL-001",
            name="Confidential",
            display_name="Confidential",
            tooltip="For internal use only",
            priority=1,
            color="#FF0000",
            is_encrypted=False,
            is_enabled=True,
            is_parent=False,
            parent_sensitivity_label_id="",
        )

        test_db._store[SensitivityLabelMetadata].append(label1)

        return test_db

    @pytest.fixture
    def get_row_tool(self):
        """Create an instance of GetRowTool."""
        return GetRowTool()

    @pytest.fixture
    def mock_db_empty(self):
        """Create an empty test database."""
        db = InMemoryDatabase.__new__(InMemoryDatabase)
        db._stem_to_model_cls = {"table_metadata": TableMetadata, "table_row_data": TableRowData}
        db._model_cls_to_stem = {TableMetadata: "table_metadata", TableRowData: "table_row_data"}
        db._store = {TableMetadata: [], TableRowData: []}
        return db

    @pytest.mark.anyio
    async def test_get_row_success(self, get_row_tool, setup_test_db):
        """Test successfully getting a row."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "ID",
            "key_value": "002",
            "datetime_format": "MM/DD/YYYY",
            "extract_sensitivity_label": False,
            "sensitivity_label_metadata": False,
        }

        # Act
        result = await get_row_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        assert "row_data" in result
        assert result["row_data"] is not None
        assert result["row_data"]["ID"] == "002"
        assert result["row_data"]["Name"] == "Jane Smith"
        assert result["row_data"]["Amount"] == "200.00"

    @pytest.mark.anyio
    async def test_get_row_not_found(self, get_row_tool, setup_test_db):
        """Test getting a row that doesn't exist."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "ID",
            "key_value": "999",  # Non-existent ID
            "datetime_format": "MM/DD/YYYY",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError) as excinfo:
            await get_row_tool.run_with_validation(setup_test_db, request_data)
        assert "not found" in str(excinfo.value)

    @pytest.mark.anyio
    async def test_get_row_invalid_key_column(self, get_row_tool, setup_test_db):
        """Test getting a row with an invalid key column."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "NonExistentColumn",  # Column doesn't exist
            "key_value": "001",
            "datetime_format": "MM/DD/YYYY",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError) as excinfo:
            await get_row_tool.run_with_validation(setup_test_db, request_data)
        assert "not found" in str(excinfo.value)

    @pytest.mark.anyio
    async def test_get_row_with_sensitivity_label(self, get_row_tool, setup_test_db):
        """Test getting a row with sensitivity label extraction."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "ID",
            "key_value": "002",
            "extract_sensitivity_label": True,
            "sensitivity_label_metadata": False,
        }

        # Act
        result = await get_row_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        assert "row_data" in result
        assert result["row_data"] is not None
        assert result["row_data"]["ID"] == "002"
        assert "sensitivityLabelId" in result["row_data"]

    @pytest.mark.anyio
    async def test_get_row_with_sensitivity_label_metadata(self, get_row_tool, setup_test_db):
        """Test getting a row with sensitivity label metadata."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "ID",
            "key_value": "002",
            "extract_sensitivity_label": True,
            "sensitivity_label_metadata": True,
        }

        # Act
        result = await get_row_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        assert "row_data" in result
        assert result["row_data"] is not None
        assert "sensitivityLabelId" in result["row_data"]
        assert "sensitivityLabelMetadata" in result["row_data"]
        assert result["row_data"]["sensitivityLabelMetadata"] is not None

    @pytest.mark.anyio
    async def test_get_row_datetime_format(self, get_row_tool, setup_test_db):
        """Test getting a row with datetime formatting."""
        # First add a row with a date field
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data = next((data for data in table_data_list if data.table_id == "TABLE-000000"), None)
        table_data.rows.append({"ID": "004", "Name": "Test User", "Amount": "500.00", "CreatedDate": "2023-01-15T10:30:00Z"})

        # Arrange
        request_data = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "table": "Table1", "key_column": "ID", "key_value": "004", "datetime_format": "MM/DD/YYYY"}

        # Act
        result = await get_row_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        assert "row_data" in result
        assert result["row_data"] is not None
        assert result["row_data"]["ID"] == "004"
        assert "CreatedDate" in result["row_data"]

    @pytest.mark.anyio
    async def test_get_row_table_not_found(self, get_row_tool, setup_test_db):
        """Test getting a row from a non-existent table."""
        # Arrange
        request_data = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "table": "NonExistentTable", "key_column": "ID", "key_value": "001"}

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await get_row_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_get_row_invalid_location(self, get_row_tool, setup_test_db):
        """Test getting a row with invalid location."""
        # Arrange
        request_data = {
            "location": "",  # Empty location
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "ID",
            "key_value": "001",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await get_row_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_get_row_invalid_document_library(self, get_row_tool, setup_test_db):
        """Test getting a row with invalid document library."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "",  # Empty document library
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "ID",
            "key_value": "001",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await get_row_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_get_row_invalid_file(self, get_row_tool, setup_test_db):
        """Test getting a row with invalid file."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "",  # Empty file
            "table": "Table1",
            "key_column": "ID",
            "key_value": "001",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await get_row_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_get_row_no_data(self, get_row_tool, mock_db_empty):
        """Test getting a row when there's no data at all."""
        # Arrange
        request_data = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "table": "Table1", "key_column": "ID", "key_value": "001"}

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await get_row_tool.run_with_validation(mock_db_empty, request_data)

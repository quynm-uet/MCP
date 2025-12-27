"""Test for the add_row_into_table tool."""

import pytest
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.internal_retail.excel.models import TableMetadata, TableRowData
from mcp_tools_library.internal_retail.excel.tools.add_row_into_table import AddRowIntoTableTool


class TestAddRowIntoTable:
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

        # Initialize with empty table data
        table_data = TableRowData(table_id="TABLE-000000", table_name="Table1", rows=[])
        test_db._store[TableRowData].append(table_data)

        return test_db

    @pytest.fixture
    def mock_db_empty(self):
        """Create an empty test database."""
        db = InMemoryDatabase.__new__(InMemoryDatabase)
        db._stem_to_model_cls = {"table_metadata": TableMetadata, "table_row_data": TableRowData}
        db._model_cls_to_stem = {TableMetadata: "table_metadata", TableRowData: "table_row_data"}
        db._store = {TableMetadata: [], TableRowData: []}
        return db

    @pytest.fixture
    def add_row_into_table_tool(self):
        """Create an instance of AddRowIntoTableTool."""
        return AddRowIntoTableTool()

    @pytest.mark.anyio
    async def test_add_row_into_table_success(self, add_row_into_table_tool, setup_test_db):
        """Test successfully adding a row to a table."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "row": {"ID": "001", "Name": "John Doe", "Amount": "100.00"},
            "datetime_format": "MM/DD/YYYY",
        }

        # Act
        await add_row_into_table_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        # Check that the row was added
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data_list = [data for data in table_data_list if data.table_id == "TABLE-000000"]
        table_data = table_data_list[0]
        assert len(table_data.rows) == 1
        assert table_data.rows[0]["ID"] == "001"
        assert table_data.rows[0]["Name"] == "John Doe"
        assert table_data.rows[0]["Amount"] == "100.00"

    @pytest.mark.anyio
    async def test_add_multiple_rows(self, add_row_into_table_tool, setup_test_db):
        """Test adding multiple rows to a table."""
        # Add first row
        request_data_1 = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "table": "Table1", "row": {"ID": "001", "Name": "John Doe", "Amount": "100.00"}}
        await add_row_into_table_tool.run_with_validation(setup_test_db, request_data_1)

        # Add second row
        request_data_2 = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "table": "Table1", "row": {"ID": "002", "Name": "Jane Smith", "Amount": "200.00"}}
        await add_row_into_table_tool.run_with_validation(setup_test_db, request_data_2)

        # Assert
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data_list = [data for data in table_data_list if data.table_id == "TABLE-000000"]
        table_data = table_data_list[0]
        assert len(table_data.rows) == 2

        # Check first row
        assert table_data.rows[0]["ID"] == "001"
        assert table_data.rows[0]["Name"] == "John Doe"
        assert table_data.rows[0]["Amount"] == "100.00"

        # Check second row
        assert table_data.rows[1]["ID"] == "002"
        assert table_data.rows[1]["Name"] == "Jane Smith"
        assert table_data.rows[1]["Amount"] == "200.00"

    @pytest.mark.anyio
    async def test_add_row_with_additional_columns(self, add_row_into_table_tool, setup_test_db):
        """Test adding a row with additional columns not in the schema."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "row": {
                "ID": "001",
                "Name": "John Doe",
                "Amount": "100.00",
                "ExtraColumn": "Extra Value",  # Column not in the schema
            },
        }

        # Act
        await add_row_into_table_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        # Check that the row was added with all columns including the extra one
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data_list = [data for data in table_data_list if data.table_id == "TABLE-000000"]
        table_data = table_data_list[0]
        assert len(table_data.rows) == 1
        assert table_data.rows[0]["ID"] == "001"
        assert table_data.rows[0]["Name"] == "John Doe"
        assert table_data.rows[0]["Amount"] == "100.00"
        assert table_data.rows[0]["ExtraColumn"] == "Extra Value"

    @pytest.mark.anyio
    async def test_add_row_with_datetime_format(self, add_row_into_table_tool, setup_test_db):
        """Test adding a row with datetime formatting."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "row": {"ID": "003", "Name": "Date Test", "Amount": "700.00", "CreatedDate": "2023-09-15T10:30:00Z"},
            "datetime_format": "MM/DD/YYYY HH:mm:ss",
        }

        # Act
        await add_row_into_table_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        # Get the table data
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data_list = [data for data in table_data_list if data.table_id == "TABLE-000000"]
        table_data = table_data_list[0]

        # Check that the row was added with the date field
        assert len(table_data.rows) >= 1
        new_row = next((row for row in table_data.rows if row["ID"] == "003"), None)
        assert new_row is not None
        assert new_row["Name"] == "Date Test"
        assert new_row["CreatedDate"] == "09/15/2023 10:30:00"

    @pytest.mark.anyio
    async def test_add_row_into_table_nonexistent_table(self, add_row_into_table_tool, setup_test_db):
        """Test adding a row to a non-existent table."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "NonExistentTable",  # Table doesn't exist
            "row": {"ID": "004", "Name": "Another User", "Amount": "600.00"},
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError) as excinfo:
            await add_row_into_table_tool.run_with_validation(setup_test_db, request_data)
        assert "Table 'NonExistentTable' not found" in str(excinfo.value)

    @pytest.mark.anyio
    async def test_add_row_invalid_location(self, add_row_into_table_tool, setup_test_db):
        """Test adding a row with invalid location."""
        # Arrange
        request_data = {
            "location": "",  # Empty location
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "row": {"ID": "005", "Name": "Test User", "Amount": "100.00"},
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await add_row_into_table_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_add_row_invalid_document_library(self, add_row_into_table_tool, setup_test_db):
        """Test adding a row with invalid document library."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "",  # Empty document library
            "file": "file.xlsx",
            "table": "Table1",
            "row": {"ID": "005", "Name": "Test User", "Amount": "100.00"},
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await add_row_into_table_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_add_row_invalid_file(self, add_row_into_table_tool, setup_test_db):
        """Test adding a row with invalid file."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "",  # Empty file
            "table": "Table1",
            "row": {"ID": "005", "Name": "Test User", "Amount": "100.00"},
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await add_row_into_table_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_add_row_empty_data(self, add_row_into_table_tool, setup_test_db):
        """Test adding a row with empty data."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "row": {},  # Empty row data
        }

        # Act
        await add_row_into_table_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        # Get the table data
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data_list = [data for data in table_data_list if data.table_id == "TABLE-000000"]
        table_data = table_data_list[0]

        # Check that an empty row was added (this is valid behavior)
        assert len(table_data.rows) >= 1

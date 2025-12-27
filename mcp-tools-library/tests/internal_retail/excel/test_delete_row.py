"""Test for the delete_row tool."""

import pytest
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.internal_retail.excel.models import TableMetadata, TableRowData
from mcp_tools_library.internal_retail.excel.tools.delete_row import DeleteRowTool


class TestDeleteRow:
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
    def delete_row_tool(self):
        """Create an instance of DeleteRowTool."""
        return DeleteRowTool()

    @pytest.mark.anyio
    async def test_delete_row_success(self, delete_row_tool, setup_test_db):
        """Test successfully deleting a row."""
        # Arrange
        request_data = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "table": "Table1", "key_column": "ID", "key_value": "002"}

        # Act
        await delete_row_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        # Check that the row was deleted
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data_list = [data for data in table_data_list if data.table_id == "TABLE-000000"]
        table_data = table_data_list[0]
        assert len(table_data.rows) == 2  # Should be 2 rows now, was 3

        # Check that the specific row is gone
        for row in table_data.rows:
            assert row["ID"] != "002"

        # Check that other rows are still there
        ids = [row["ID"] for row in table_data.rows]
        assert "001" in ids
        assert "003" in ids

    @pytest.mark.anyio
    async def test_delete_row_not_found(self, delete_row_tool, setup_test_db):
        """Test deleting a row that doesn't exist."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "ID",
            "key_value": "999",  # Non-existent ID
        }

        # Act
        with pytest.raises(Tool.ExecutionError) as excinfo:
            await delete_row_tool.run_with_validation(setup_test_db, request_data)

        # Assert the specific error message
        assert "not found" in str(excinfo.value)

        # Assert
        # Table should be unchanged
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data_list = [data for data in table_data_list if data.table_id == "TABLE-000000"]
        table_data = table_data_list[0]
        assert len(table_data.rows) == 3  # Still all 3 rows

        # All original rows should still be there
        ids = [row["ID"] for row in table_data.rows]
        assert "001" in ids
        assert "002" in ids
        assert "003" in ids

    @pytest.mark.anyio
    async def test_delete_row_with_invalid_key_column(self, delete_row_tool, setup_test_db):
        """Test deleting a row using a key column that doesn't exist."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "NonExistentColumn",  # Column doesn't exist
            "key_value": "001",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError) as excinfo:
            await delete_row_tool.run_with_validation(setup_test_db, request_data)
        assert "not found" in str(excinfo.value)

        # Verify table is unchanged
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data_list = [data for data in table_data_list if data.table_id == "TABLE-000000"]
        table_data = table_data_list[0]
        assert len(table_data.rows) == 3  # Still all 3 rows

    @pytest.mark.anyio
    async def test_delete_row_nonexistent_table(self, delete_row_tool, setup_test_db):
        """Test deleting a row from a table that doesn't exist."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "NonExistentTable",  # Table doesn't exist
            "key_column": "ID",
            "key_value": "001",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError) as excinfo:
            await delete_row_tool.run_with_validation(setup_test_db, request_data)
        assert "Table 'NonExistentTable' not found" in str(excinfo.value)

    @pytest.mark.anyio
    async def test_delete_row_empty_table_data(self, delete_row_tool, setup_test_db):
        """Test deleting a row from a table with no data."""
        # First, clear the table data
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data = next((data for data in table_data_list if data.table_id == "TABLE-000000"), None)
        table_data.rows = []

        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "ID",
            "key_value": "001",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError) as excinfo:
            await delete_row_tool.run_with_validation(setup_test_db, request_data)
        assert "No data found for table" in str(excinfo.value)

    @pytest.mark.anyio
    async def test_delete_row_invalid_location(self, delete_row_tool, setup_test_db):
        """Test deleting a row with invalid location."""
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
            await delete_row_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_delete_row_invalid_document_library(self, delete_row_tool, setup_test_db):
        """Test deleting a row with invalid document library."""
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
            await delete_row_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_delete_row_invalid_file(self, delete_row_tool, setup_test_db):
        """Test deleting a row with invalid file."""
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
            await delete_row_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_delete_row_no_database(self, delete_row_tool, mock_db_empty):
        """Test deleting a row when there's no data at all."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "ID",
            "key_value": "001",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await delete_row_tool.run_with_validation(mock_db_empty, request_data)

    @pytest.mark.anyio
    async def test_delete_row_duplicate_key_values(self, delete_row_tool, setup_test_db):
        """Test deleting a row when there are multiple rows with the same key value (should delete only the first)."""
        # First, add a duplicate row
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data = next((data for data in table_data_list if data.table_id == "TABLE-000000"), None)
        duplicate_row = {"ID": "001", "Name": "Duplicate John", "Amount": "150.00"}
        table_data.rows.append(duplicate_row)

        # Now we have two rows with ID=001
        assert len([row for row in table_data.rows if row["ID"] == "001"]) == 2

        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "ID",
            "key_value": "001",
        }

        # Act
        await delete_row_tool.run_with_validation(setup_test_db, request_data)

        # Assert - should have deleted only the first matching row
        remaining_rows = [row for row in table_data.rows if row["ID"] == "001"]
        assert len(remaining_rows) == 1
        assert remaining_rows[0]["Name"] == "Duplicate John"  # The second row should remain

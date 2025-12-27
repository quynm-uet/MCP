"""Test for the update_row tool."""

import pytest
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.internal_retail.excel.models import TableMetadata, TableRowData
from mcp_tools_library.internal_retail.excel.tools.update_row import UpdateRowTool


class TestUpdateRow:
    @pytest.fixture
    def test_db(self):
        """Create a test database."""
        # Create an in-memory database for testing (not using files)
        return InMemoryDatabase.__new__(InMemoryDatabase)

    @pytest.fixture
    def setup_test_db(self, test_db):
        """Set up the test database with test data."""
        # Initialize the database mappings
        test_db._stem_to_model_cls = {"table_metadata": TableMetadata, "table_row_data": TableRowData}
        test_db._model_cls_to_stem = {TableMetadata: "table_metadata", TableRowData: "table_row_data"}

        # Create a table metadata
        table = TableMetadata(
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

        # Create table row data
        table_data = TableRowData(
            table_id="TABLE-000000",
            table_name="Table1",
            rows=[
                {"ID": "001", "Name": "John Doe", "Amount": "100.00"},
                {
                    "ID": "002",
                    "Name": "Jane Smith",  # Initial name before update
                    "Amount": "200.00",  # Initial amount before update
                },
                {"ID": "003", "Name": "Bob Johnson", "Amount": "300.00"},
            ],
        )

        # Initialize the database store with our test data
        test_db._store = {TableMetadata: [table], TableRowData: [table_data]}

        return test_db

    @pytest.fixture
    def update_row_tool(self):
        """Create an instance of UpdateRowTool."""
        return UpdateRowTool()

    @pytest.fixture
    def mock_db_empty(self):
        """Create an empty test database."""
        db = InMemoryDatabase.__new__(InMemoryDatabase)
        db._stem_to_model_cls = {"table_metadata": TableMetadata, "table_row_data": TableRowData}
        db._model_cls_to_stem = {TableMetadata: "table_metadata", TableRowData: "table_row_data"}
        db._store = {TableMetadata: [], TableRowData: []}
        return db

    @pytest.mark.anyio
    async def test_update_row_success(self, update_row_tool, setup_test_db):
        """Test successfully updating a row."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "ID",
            "key_value": "002",
            "item_properties": {
                "Name": "Jane Doe",  # Updated from "Jane Smith"
                "Amount": "250.00",  # Updated from "200.00"
            },
            "datetime_format": "MM/DD/YYYY",
        }

        # Act
        await update_row_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        # Get the updated table data
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data = next((data for data in table_data_list if data.table_id == "TABLE-000000"), None)

        # Find the updated row
        updated_row = next((row for row in table_data.rows if row["ID"] == "002"), None)

        # Verify the row was updated
        assert updated_row is not None
        assert updated_row["Name"] == "Jane Doe"
        assert updated_row["Amount"] == "250.00"

        # Check that other rows remain unchanged
        row1 = next((row for row in table_data.rows if row["ID"] == "001"), None)
        assert row1 is not None
        assert row1["Name"] == "John Doe"
        assert row1["Amount"] == "100.00"

        row3 = next((row for row in table_data.rows if row["ID"] == "003"), None)
        assert row3 is not None
        assert row3["Name"] == "Bob Johnson"
        assert row3["Amount"] == "300.00"

    @pytest.mark.anyio
    async def test_update_row_not_found(self, update_row_tool, setup_test_db):
        """Test updating a row that doesn't exist."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "ID",
            "key_value": "999",  # Non-existent ID
            "item_properties": {"Name": "New User", "Amount": "500.00"},
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError) as excinfo:
            await update_row_tool.run_with_validation(setup_test_db, request_data)
        assert "not found" in str(excinfo.value)

    @pytest.mark.anyio
    async def test_update_row_with_new_property(self, update_row_tool, setup_test_db):
        """Test updating a row with a new property."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "ID",
            "key_value": "003",
            "item_properties": {
                "Email": "bob@example.com"  # New property not in original row
            },
        }

        # Act
        await update_row_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        # Get the table data
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data = next((data for data in table_data_list if data.table_id == "TABLE-000000"), None)

        # Find the updated row
        updated_row = next((row for row in table_data.rows if row["ID"] == "003"), None)

        # Verify the new property was added
        assert updated_row is not None
        assert "Email" in updated_row
        assert updated_row["Email"] == "bob@example.com"

        # Verify original properties remain unchanged
        assert updated_row["Name"] == "Bob Johnson"
        assert updated_row["Amount"] == "300.00"

        # Verify other rows remain unchanged
        row1 = next((row for row in table_data.rows if row["ID"] == "001"), None)
        assert row1 is not None
        assert row1["Name"] == "John Doe"
        assert row1["Amount"] == "100.00"

        row2 = next((row for row in table_data.rows if row["ID"] == "002"), None)
        assert row2 is not None
        assert row2["Name"] == "Jane Smith"
        assert row2["Amount"] == "200.00"

    @pytest.mark.anyio
    async def test_update_row_with_datetime_field(self, update_row_tool, setup_test_db):
        """Test updating a row with a datetime field."""
        # First add a row with a date field
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data = next((data for data in table_data_list if data.table_id == "TABLE-000000"), None)
        table_data.rows.append({"ID": "004", "Name": "Test User", "Amount": "500.00", "CreatedDate": "2023-01-15T10:30:00Z"})

        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "ID",
            "key_value": "004",
            "item_properties": {
                "Name": "Updated User",
                "CreatedDate": "2023-05-20T14:45:00Z",  # Updated date
            },
            "datetime_format": "MM/DD/YYYY HH:mm:ss",
        }

        # Act
        await update_row_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data = next((data for data in table_data_list if data.table_id == "TABLE-000000"), None)
        updated_row = next((row for row in table_data.rows if row["ID"] == "004"), None)

        assert updated_row is not None
        assert updated_row["Name"] == "Updated User"
        assert "CreatedDate" in updated_row
        assert updated_row["CreatedDate"] == "05/20/2023 14:45:00"

    @pytest.mark.anyio
    async def test_update_row_invalid_location(self, update_row_tool, setup_test_db):
        """Test updating a row with invalid location."""
        # Arrange
        request_data = {
            "location": "",  # Empty location
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "ID",
            "key_value": "001",
            "item_properties": {"Name": "Updated Name"},
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await update_row_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_update_row_invalid_document_library(self, update_row_tool, setup_test_db):
        """Test updating a row with invalid document library."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "",  # Empty document library
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "ID",
            "key_value": "001",
            "item_properties": {"Name": "Updated Name"},
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await update_row_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_update_row_invalid_file(self, update_row_tool, setup_test_db):
        """Test updating a row with invalid file."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "",  # Empty file
            "table": "Table1",
            "key_column": "ID",
            "key_value": "001",
            "item_properties": {"Name": "Updated Name"},
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await update_row_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_update_row_no_table_data(self, update_row_tool, setup_test_db):
        """Test updating a row in a table with no data."""
        # Arrange
        # First, clear the row data
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data = next((data for data in table_data_list if data.table_id == "TABLE-000000"), None)
        table_data.rows = []

        request_data = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "table": "Table1", "key_column": "ID", "key_value": "001", "item_properties": {"Name": "Updated Name"}}

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await update_row_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_update_row_table_not_found(self, update_row_tool, setup_test_db):
        """Test updating a row in a non-existent table."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "NonExistentTable",
            "key_column": "ID",
            "key_value": "001",
            "item_properties": {"Name": "Updated Name"},
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await update_row_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_update_row_empty_properties(self, update_row_tool, setup_test_db):
        """Test updating a row with empty properties."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "ID",
            "key_value": "001",
            "item_properties": {},  # Empty properties
        }

        # Act
        await update_row_tool.run_with_validation(setup_test_db, request_data)

        # Assert - row should remain unchanged
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data = next((data for data in table_data_list if data.table_id == "TABLE-000000"), None)
        row = next((row for row in table_data.rows if row["ID"] == "001"), None)

        assert row is not None
        assert row["Name"] == "John Doe"
        assert row["Amount"] == "100.00"

"""Test for the add_key_column_to_table tool."""

import pytest
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.internal_retail.excel.models import TableMetadata, TableRowData
from mcp_tools_library.internal_retail.excel.tools.add_key_column_to_table import AddKeyColumnToTableTool


class TestAddKeyColumnToTable:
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

        # Create row data for Table1
        table1_rows = [{"ID": "001", "Name": "John Doe", "Amount": "100.00"}, {"ID": "002", "Name": "Jane Smith", "Amount": "200.00"}]

        # Create table row data object
        table_row_data = TableRowData(table_id="TABLE-000000", table_name="Table1", rows=table1_rows)

        # Initialize the database store with our test data
        test_db._store = {TableMetadata: [table1], TableRowData: [table_row_data]}

        return test_db

    @pytest.fixture
    def add_key_column_to_table_tool(self):
        """Create an instance of AddKeyColumnToTableTool."""
        return AddKeyColumnToTableTool()

    @pytest.mark.anyio
    async def test_add_key_column_to_table_success(self, add_key_column_to_table_tool, setup_test_db):
        """Test successfully adding a key column to a table."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            "key_column": "KeyID",
        }

        # Act
        await add_key_column_to_table_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        # Check that the key column was added to all rows
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data = next((data for data in table_data_list if data.table_id == "TABLE-000000"), None)
        for row in table_data.rows:
            assert "KeyID" in row
            assert row["KeyID"] == ""  # Should be empty initially

    @pytest.mark.anyio
    async def test_add_key_column_to_table_default_name(self, add_key_column_to_table_tool, setup_test_db):
        """Test adding a key column with default name."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table": "Table1",
            # key_column is omitted, should default to "ID"
        }

        # Act
        await add_key_column_to_table_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        # Check that the default key column was added to all rows
        table_data_list = setup_test_db.get_all(TableRowData)
        table_data = next((data for data in table_data_list if data.table_id == "TABLE-000000"), None)
        for row in table_data.rows:
            assert "ID" in row  # Default is still "ID"

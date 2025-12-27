"""Test for the create_table tool."""

import pytest
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.internal_retail.excel.models import TableMetadata
from mcp_tools_library.internal_retail.excel.tools.create_table import CreateTableTool


class TestCreateTable:
    @pytest.fixture
    def test_db(self):
        """Create a test database."""
        # Create an in-memory database for testing (not using files)
        return InMemoryDatabase.__new__(InMemoryDatabase)

    @pytest.fixture
    def setup_test_db(self, test_db):
        """Set up the test database with empty data."""
        # Initialize the database with empty data
        test_db._stem_to_model_cls = {"table_metadata": TableMetadata}
        test_db._model_cls_to_stem = {TableMetadata: "table_metadata"}
        test_db._store = {TableMetadata: []}
        return test_db

    @pytest.fixture
    def create_table_tool(self):
        """Create an instance of CreateTableTool."""
        return CreateTableTool()

    @pytest.mark.anyio
    async def test_create_table_with_custom_name(self, create_table_tool, setup_test_db):
        """Test creating a table with a custom name."""
        # Arrange
        request_data = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "table_name": "MyCustomTable", "table_range": "A1:D10", "columns_names": "ID,Name,Amount,Date"}

        # Act
        result = await create_table_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        assert result["name"] == "MyCustomTable"
        assert result["title"] == "MyCustomTable"

        # Check that the table was added to the database
        tables = setup_test_db.get_all(TableMetadata)
        assert len(tables) == 1
        assert tables[0].name == "MyCustomTable"

        # Check that the schema was created correctly
        table_schema = result["table_schema"]
        assert "properties" in table_schema
        assert "ID" in table_schema["properties"]
        assert "Name" in table_schema["properties"]
        assert "Amount" in table_schema["properties"]
        assert "Date" in table_schema["properties"]

    @pytest.mark.anyio
    async def test_create_table_with_default_name(self, create_table_tool, setup_test_db):
        """Test creating a table with a default name."""
        # Arrange
        request_data = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "table_range": "A1:D10", "columns_names": "ID,Name,Amount,Date"}

        # Act
        result = await create_table_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        assert result["name"] == "Table1"  # Default name should be Table1 since it's the first table

        # Check that the table was added to the database
        tables = setup_test_db.get_all(TableMetadata)
        assert len(tables) == 1
        assert tables[0].name == "Table1"

    @pytest.mark.anyio
    async def test_create_multiple_tables(self, create_table_tool, setup_test_db):
        """Test creating multiple tables."""
        # Create first table
        request_data_1 = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "table_name": "SalesTable", "table_range": "A1:D10", "columns_names": "ID,Product,Quantity,Price"}
        await create_table_tool.run_with_validation(setup_test_db, request_data_1)

        # Create second table
        request_data_2 = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "table_name": "CustomerTable", "table_range": "F1:H10", "columns_names": "CustomerID,Name,Email"}
        result_2 = await create_table_tool.run_with_validation(setup_test_db, request_data_2)

        # Assert
        assert result_2["name"] == "CustomerTable"

        # Check that both tables were added to the database
        tables = setup_test_db.get_all(TableMetadata)
        assert len(tables) == 2

        table_names = [table.name for table in tables]
        assert "SalesTable" in table_names
        assert "CustomerTable" in table_names

        # Check that each table has its own unique ID
        table_ids = [table.id for table in tables]
        assert len(table_ids) == len(set(table_ids))  # All IDs should be unique

    @pytest.mark.anyio
    async def test_create_table_with_semicolon_column_names(self, create_table_tool, setup_test_db):
        """Test creating a table with semicolon-separated column names."""
        # Arrange
        request_data = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "table_name": "TableSemicolon", "table_range": "A1:D10", "columns_names": "ID;Name;Amount;Date"}

        # Act
        result = await create_table_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        assert result["name"] == "TableSemicolon"

        # Check that the schema was created correctly
        table_schema = result["table_schema"]
        assert "properties" in table_schema
        assert "ID" in table_schema["properties"]
        assert "Name" in table_schema["properties"]
        assert "Amount" in table_schema["properties"]
        assert "Date" in table_schema["properties"]

    @pytest.mark.anyio
    async def test_create_table_without_column_names(self, create_table_tool, setup_test_db):
        """Test creating a table without specifying column names."""
        # Arrange
        request_data = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "table_name": "NoColumns", "table_range": "A1:D10"}

        # Act
        result = await create_table_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        assert result["name"] == "NoColumns"

        # Schema should be empty but valid
        table_schema = result["table_schema"]
        assert "properties" in table_schema
        assert len(table_schema["properties"]) == 0

    @pytest.mark.anyio
    async def test_create_table_with_empty_column_names(self, create_table_tool, setup_test_db):
        """Test creating a table with empty column names string."""
        # Arrange
        request_data = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "table_name": "EmptyColumns", "table_range": "A1:D10", "columns_names": ""}

        # Act
        result = await create_table_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        assert result["name"] == "EmptyColumns"

        # Schema should be empty but valid
        table_schema = result["table_schema"]
        assert "properties" in table_schema
        assert len(table_schema["properties"]) == 0

    @pytest.mark.anyio
    async def test_create_table_with_whitespace_column_names(self, create_table_tool, setup_test_db):
        """Test creating a table with whitespace in column names."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table_name": "WhitespaceColumns",
            "table_range": "A1:D10",
            "columns_names": "ID, Name With Space, Amount, Date Time",
        }

        # Act
        result = await create_table_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        assert result["name"] == "WhitespaceColumns"

        # Check that the schema handles spaces correctly
        table_schema = result["table_schema"]
        assert "properties" in table_schema
        assert "ID" in table_schema["properties"]
        assert "Name With Space" in table_schema["properties"]
        assert "Amount" in table_schema["properties"]
        assert "Date Time" in table_schema["properties"]

    @pytest.mark.anyio
    async def test_create_table_invalid_location(self, create_table_tool, setup_test_db):
        """Test creating a table with invalid location."""
        # Arrange
        request_data = {
            "location": "",  # Empty location
            "document_library": "Documents",
            "file": "file.xlsx",
            "table_name": "InvalidTable",
            "table_range": "A1:D10",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await create_table_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_create_table_invalid_document_library(self, create_table_tool, setup_test_db):
        """Test creating a table with invalid document library."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "",  # Empty document library
            "file": "file.xlsx",
            "table_name": "InvalidTable",
            "table_range": "A1:D10",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await create_table_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_create_table_invalid_file(self, create_table_tool, setup_test_db):
        """Test creating a table with invalid file."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "",  # Empty file
            "table_name": "InvalidTable",
            "table_range": "A1:D10",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await create_table_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_create_table_invalid_range(self, create_table_tool, setup_test_db):
        """Test creating a table with invalid range."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "file.xlsx",
            "table_name": "InvalidTable",
            "table_range": "",  # Empty range
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await create_table_tool.run_with_validation(setup_test_db, request_data)

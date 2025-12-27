"""Test for the get_tables tool."""

import pytest
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.internal_retail.excel.models import SensitivityLabelMetadata, Table, TableMetadata
from mcp_tools_library.internal_retail.excel.tools.get_tables import GetTablesTool


class TestGetTables:
    @pytest.fixture
    def test_db(self):
        """Create a test database."""
        # Create an in-memory database for testing (not using files)
        return InMemoryDatabase.__new__(InMemoryDatabase)

    @pytest.fixture
    def setup_test_db(self, test_db):
        """Set up the test database with test tables."""
        # Initialize the database with empty data
        test_db._stem_to_model_cls = {"table_metadata": TableMetadata, "sensitivity_label_metadata": SensitivityLabelMetadata, "table": Table}
        test_db._model_cls_to_stem = {TableMetadata: "table_metadata", SensitivityLabelMetadata: "sensitivity_label_metadata", Table: "table"}

        # Create test table metadata
        test_table_metadata_1 = TableMetadata(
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

        test_table_metadata_2 = TableMetadata(
            id="TABLE-000001",
            name="Table2",
            title="Customer Data",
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

        # Create Table objects with the same IDs as the metadata
        test_table_1 = Table(
            id="TABLE-000000",
            name="Table1",
            show_banded_columns=True,
            highlight_first_column=False,
            highlight_last_column=False,
            show_banded_rows=True,
            show_filter_button=True,
            show_headers=True,
            show_totals=False,
            style="TableStyleMedium2",
        )

        test_table_2 = Table(
            id="TABLE-000001",
            name="Table2",
            show_banded_columns=True,
            highlight_first_column=False,
            highlight_last_column=False,
            show_banded_rows=True,
            show_filter_button=True,
            show_headers=True,
            show_totals=False,
            style="TableStyleMedium2",
        )

        # Add test sensitivity label data
        test_sensitivity_label = SensitivityLabelMetadata(
            sensitivity_label_id="LABEL-001",
            name="Public",
            display_name="Public",
            tooltip="Information approved for public access",
            priority=0,
            color="green",
            is_encrypted=False,
            is_enabled=True,
            is_parent=True,
            parent_sensitivity_label_id="",
        )

        # Add the tables, metadata, and sensitivity labels to the test database
        test_db._store = {TableMetadata: [test_table_metadata_1, test_table_metadata_2], SensitivityLabelMetadata: [test_sensitivity_label], Table: [test_table_1, test_table_2]}

        return test_db

    @pytest.fixture
    def mock_db_empty(self):
        """Create an empty test database."""
        db = InMemoryDatabase.__new__(InMemoryDatabase)
        db._stem_to_model_cls = {"table_metadata": TableMetadata, "sensitivity_label_metadata": SensitivityLabelMetadata, "table": Table}
        db._model_cls_to_stem = {TableMetadata: "table_metadata", SensitivityLabelMetadata: "sensitivity_label_metadata", Table: "table"}
        db._store = {TableMetadata: [], SensitivityLabelMetadata: [], Table: []}
        return db

    @pytest.fixture
    def mock_db_no_labels(self):
        """Create a test database with tables but no sensitivity labels."""
        db = InMemoryDatabase.__new__(InMemoryDatabase)
        db._stem_to_model_cls = {"table_metadata": TableMetadata, "sensitivity_label_metadata": SensitivityLabelMetadata, "table": Table}
        db._model_cls_to_stem = {TableMetadata: "table_metadata", SensitivityLabelMetadata: "sensitivity_label_metadata", Table: "table"}

        # Create test table metadata
        test_table_metadata = TableMetadata(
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

        # Create Table object
        test_table = Table(
            id="TABLE-000000",
            name="Table1",
            show_banded_columns=True,
            highlight_first_column=False,
            highlight_last_column=False,
            show_banded_rows=True,
            show_filter_button=True,
            show_headers=True,
            show_totals=False,
            style="TableStyleMedium2",
        )

        # Add table metadata and table to the database, no sensitivity labels
        db._store = {TableMetadata: [test_table_metadata], SensitivityLabelMetadata: [], Table: [test_table]}

        return db

    @pytest.fixture
    def get_tables_tool(self):
        """Create an instance of GetTablesTool."""
        return GetTablesTool()

    @pytest.mark.anyio
    async def test_get_tables_success(self, get_tables_tool, setup_test_db):
        """Test successfully getting tables."""
        # Arrange
        request_data = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "extract_sensitivity_label": False, "sensitivity_label_metadata": False}

        # Act
        result = await get_tables_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        assert "value" in result
        assert isinstance(result["value"], list)
        assert len(result["value"]) == 2

        # Find tables by id in the result value
        table_1 = next((t for t in result["value"] if t["id"] == "TABLE-000000"), None)
        table_2 = next((t for t in result["value"] if t["id"] == "TABLE-000001"), None)

        assert table_1 is not None
        assert table_1["name"] == "Table1"

        assert table_2 is not None
        assert table_2["name"] == "Table2"

        # When extract_sensitivity_label is False, the key won't be present in the result
        assert "sensitivity_label_info" not in result

    @pytest.mark.anyio
    async def test_get_tables_with_sensitivity_labels(self, get_tables_tool, setup_test_db):
        """Test getting tables with sensitivity labels."""
        # Arrange
        request_data = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "extract_sensitivity_label": True, "sensitivity_label_metadata": True}

        # Act
        result = await get_tables_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        assert "value" in result
        assert isinstance(result["value"], list)
        assert len(result["value"]) == 2

        # Sensitivity label info should be present when requested
        assert result["sensitivity_label_info"] is not None
        assert isinstance(result["sensitivity_label_info"], list)
        assert len(result["sensitivity_label_info"]) > 0

        # Verify the sensitivity label data structure
        label = result["sensitivity_label_info"][0]
        assert "sensitivity_label_id" in label
        assert "name" in label
        assert "display_name" in label
        assert "tooltip" in label
        assert "priority" in label
        assert "color" in label
        assert "is_encrypted" in label
        assert "is_enabled" in label
        assert "is_parent" in label
        assert "parent_sensitivity_label_id" in label

        # Verify the specific values from our implementation
        # The get_tables implementation uses the actual labels from sensitivity_label_metadata.json
        assert label["sensitivity_label_id"] == "LABEL-001"
        assert label["name"] == "Public"
        assert label["display_name"] == "Public"

    @pytest.mark.anyio
    async def test_get_tables_extract_label_without_metadata(self, get_tables_tool, setup_test_db):
        """Test getting tables with sensitivity label extraction but without metadata."""
        # Arrange
        request_data = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "extract_sensitivity_label": True, "sensitivity_label_metadata": False}

        # Act
        result = await get_tables_tool.run_with_validation(setup_test_db, request_data)

        # Assert
        assert "value" in result
        assert isinstance(result["value"], list)
        assert len(result["value"]) == 2

        # Sensitivity label info should be present (but with simplified metadata)
        assert "sensitivity_label_info" in result
        assert isinstance(result["sensitivity_label_info"], list)
        assert len(result["sensitivity_label_info"]) == 0, "Expected no sensitivity labels"

    @pytest.mark.anyio
    async def test_get_tables_empty_database(self, get_tables_tool, mock_db_empty):
        """Test getting tables from an empty database."""
        # Arrange
        request_data = {"location": "me", "document_library": "Documents", "file": "file.xlsx"}

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await get_tables_tool.run_with_validation(mock_db_empty, request_data)

    @pytest.mark.anyio
    async def test_get_tables_invalid_location(self, get_tables_tool, setup_test_db):
        """Test getting tables with invalid location."""
        # Arrange
        request_data = {
            "location": "",  # Empty location
            "document_library": "Documents",
            "file": "file.xlsx",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await get_tables_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_get_tables_invalid_document_library(self, get_tables_tool, setup_test_db):
        """Test getting tables with invalid document library."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "",  # Empty document library
            "file": "file.xlsx",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await get_tables_tool.run_with_validation(setup_test_db, request_data)

    @pytest.mark.anyio
    async def test_get_tables_no_sensitivity_labels(self, get_tables_tool, mock_db_no_labels):
        """Test that an error is raised when sensitivity labels are requested but none exist."""
        # Arrange
        request_data = {"location": "me", "document_library": "Documents", "file": "file.xlsx", "extract_sensitivity_label": True, "sensitivity_label_metadata": True}

        # Act & Assert
        with pytest.raises(Tool.ExecutionError) as error:
            await get_tables_tool.run_with_validation(mock_db_no_labels, request_data)

        # Verify the error message
        assert "No sensitivity labels found in the database" in str(error.value)

    @pytest.mark.anyio
    async def test_get_tables_invalid_file(self, get_tables_tool, setup_test_db):
        """Test getting tables with invalid file."""
        # Arrange
        request_data = {
            "location": "me",
            "document_library": "Documents",
            "file": "",  # Empty file
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError):
            await get_tables_tool.run_with_validation(setup_test_db, request_data)

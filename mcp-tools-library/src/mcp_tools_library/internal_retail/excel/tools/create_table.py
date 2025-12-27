"""Tool implementation for creating a table in an Excel file."""

from typing import Any, Dict, List, Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from mcp_core.utils.schema_utils import get_schema_without_refs
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.internal_retail.excel.models import (
    TableCapabilitiesMetadata,
    TableFilterRestrictionsMetadata,
    TableMetadata,
    TableSelectRestrictionsMetadata,
    TableSortRestrictionsMetadata,
)


class CreateTableInput(BaseModel):
    """Input for create_table tool."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        alias_generator=None,
        validate_assignment=True,
        serialization_alias_generator=lambda field_name: field_name.replace("_", "") if field_name.endswith("_") else field_name,
    )

    location: str = Field(..., description="Identifies the storage location; can be 'me', SharePoint Site URL, user's UPN, or group/site identifiers.", examples=["me"])
    document_library: str = Field(..., description="Name of the document library that contains the Excel file.", examples=["Documents"])
    file: str = Field(..., description="Name or identifier of the Excel file.", examples=["file.xlsx"])
    table_name: Optional[str] = Field(None, description="Desired name for the new table.", examples=["MyTable"])
    table_range: str = Field(..., description="Address of the table in A1 notation.", examples=["A1:D10"])
    columns_names: Optional[str] = Field(None, description="Names for the table columns, separated by commas or semicolons.", examples=["ID,Name,Amount,Date"])


class CreateTableOutput(BaseModel):
    """Output for create_table tool."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        alias_generator=None,
        validate_assignment=True,
        serialization_alias_generator=lambda field_name: field_name.replace("_", "") if field_name.endswith("_") else field_name,
    )

    id: str = Field(..., description="Table ID")
    name: str = Field(..., description="Table name")
    title: str = Field(..., description="Table title")
    x_ms_permission: str = Field(..., description="Table permission level")
    x_ms_capabilities: Dict[str, Any] = Field(..., description="Metadata for table capabilities")
    table_schema: Dict[str, Any] = Field(..., description="Table schema details")
    referenced_entities: Dict[str, Any] = Field(..., description="Referenced entities within the table")
    web_url: str = Field(..., description="Web URL link to the table")


class CreateTableTool(Tool):
    """Tool implementation for creating a table in an Excel file."""

    @property
    def name(self) -> str:
        return "create_table"

    @property
    def description(self) -> str:
        return "Creates a new table in an Excel file from a specified range."

    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(CreateTableInput)

    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(CreateTableOutput)

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateTableInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CreateTableOutput

    async def run(self, db: InMemoryDatabase, request: CreateTableInput) -> CreateTableOutput:
        """
        Creates a new table in an Excel file from a specified range.

        Args:
            db: The in-memory database instance.
            request: The request containing table creation parameters.

        Returns:
            Information about the newly created table.

        Raises:
            Tool.ExecutionError: If the table cannot be created.
        """
        try:
            # Extract and validate arguments
            location = request.location
            document_library = request.document_library
            file_name = request.file
            table_range = request.table_range
            columns_names = request.columns_names

            # Get existing tables from the database
            tables = db.get_all(TableMetadata)
            table_name = request.table_name or f"Table{len(tables) + 1}"

            # Check if table name already exists in the specified file
            for existing_table in tables:
                if existing_table.name == table_name and existing_table.location == location and existing_table.document_library == document_library and existing_table.file == file_name:
                    raise Tool.ExecutionError(f"Table '{table_name}' already exists in the specified file")

            # Validate the location and file path
            if not location:
                raise Tool.ExecutionError("Location cannot be empty")
            if not document_library:
                raise Tool.ExecutionError("Document library cannot be empty")
            if not file_name:
                raise Tool.ExecutionError("File name cannot be empty")
            if not table_range:
                raise Tool.ExecutionError("Table range cannot be empty")

            # Generate a deterministic ID for the new table
            table_id = self._generate_table_id(tables)

            # Create metadata for the new table
            table_metadata = TableMetadata(
                id=table_id,
                name=table_name,
                title=table_name,
                x_ms_permission="readwrite",
                x_ms_capabilities=TableCapabilitiesMetadata(
                    sort_restrictions=TableSortRestrictionsMetadata(sortable=True, unsortable_properties=[], ascending_only_properties=[]),
                    filter_restrictions=TableFilterRestrictionsMetadata(filterable=True, non_filterable_properties=[], required_properties=[]),
                    select_restrictions=TableSelectRestrictionsMetadata(selectable=True),
                    is_only_server_pagable=False,
                    filter_function_support=[],
                    server_paging_options=[],
                ),
                table_schema=self._create_schema(columns_names),
                referenced_entities={"range": table_range},  # Store the table range in referenced_entities
                web_url="",
                location=location,
                document_library=document_library,
                file=file_name,
            )

            # Save the new table to the database
            db.create(table_metadata)

            # Return the table metadata as the output
            return CreateTableOutput(
                id=table_metadata.id,
                name=table_metadata.name,
                title=table_metadata.title,
                x_ms_permission=table_metadata.x_ms_permission,
                x_ms_capabilities=table_metadata.x_ms_capabilities.model_dump(),
                table_schema=table_metadata.table_schema,
                referenced_entities=table_metadata.referenced_entities,
                web_url=table_metadata.web_url,
            )
        except Tool.ExecutionError:
            # Re-raise ExecutionError exceptions as they are already properly formatted
            raise
        except Exception as e:
            # Catch any other exceptions and convert them to ExecutionError
            error_message = f"Failed to create table: {str(e)}"
            raise Tool.ExecutionError(error_message)

    def _generate_table_id(self, existing_tables: List[TableMetadata]) -> str:
        """
        Generate a deterministic table ID (not using random libraries).

        Args:
            existing_tables: List of existing tables in the database.

        Returns:
            A unique table ID that doesn't exist in the database.
        """
        # Define prefixes for table IDs
        PREFIX_FOR_NEW_IDS = "TABLE"

        # Get all existing table IDs
        existing_ids = {table.id for table in existing_tables}

        # Start count from 1
        count = 1

        # Generate a new ID that doesn't exist in the database
        while True:
            new_id = f"{PREFIX_FOR_NEW_IDS}-{count:06d}"
            if new_id not in existing_ids:
                return new_id
            count += 1

    def _create_schema(self, columns_names: str = None) -> Dict[str, Any]:
        """
        Create a schema for the table based on column names.

        Args:
            columns_names: Optional comma or semicolon separated list of column names.

        Returns:
            Dictionary representing the table schema.
        """
        schema = {"type": "object", "properties": {}}

        if columns_names:
            # Split by comma or semicolon
            if ";" in columns_names:
                columns = columns_names.split(";")
            else:
                columns = columns_names.split(",")

            # Create properties for each column
            for column in columns:
                column = column.strip()
                if column:
                    schema["properties"][column] = {"type": "string", "title": column}

        return schema

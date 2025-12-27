"""Tool implementation for adding a key column to an Excel table."""

from typing import Any, Dict, Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from mcp_core.utils.schema_utils import get_schema_without_refs
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.internal_retail.excel.models import TableMetadata, TableRowData


class AddKeyColumnToTableInput(BaseModel):
    """Input for add_key_column_to_table tool."""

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
    table: str = Field(..., description="Name of the table to which the key column will be added.", examples=["Table1"])
    key_column: Optional[str] = Field(None, description="Name of the new key column to add.", examples=["ID"])


class AddKeyColumnToTableOutput(BaseModel):
    """Output for add_key_column_to_table tool."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        alias_generator=None,
        validate_assignment=True,
        serialization_alias_generator=lambda field_name: field_name.replace("_", "") if field_name.endswith("_") else field_name,
    )

    pass


class AddKeyColumnToTableTool(Tool):
    """Tool implementation for adding a key column to an Excel table."""

    @property
    def name(self) -> str:
        return "add_key_column_to_table"

    @property
    def description(self) -> str:
        return "Appends a key column to an existing Excel table."

    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(AddKeyColumnToTableInput)

    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(AddKeyColumnToTableOutput)

    @property
    def request_model(self) -> Type[BaseModel]:
        return AddKeyColumnToTableInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return AddKeyColumnToTableOutput

    async def run(self, db: InMemoryDatabase, request: AddKeyColumnToTableInput) -> AddKeyColumnToTableOutput:
        """
        Appends a key column to an existing Excel table.

        Args:
            db: The in-memory database instance.
            request: The request containing table and column information.

        Returns:
            An empty output object indicating success.

        Raises:
            Tool.ExecutionError: If the table is not found or the operation fails.
        """
        try:
            # Extract and validate arguments
            location = request.location
            document_library = request.document_library
            file_name = request.file
            table_name = request.table
            key_column = request.key_column or "ID"

            # Validate the location and file path
            if not location:
                raise Tool.ExecutionError("Location cannot be empty")
            if not document_library:
                raise Tool.ExecutionError("Document library cannot be empty")
            if not file_name:
                raise Tool.ExecutionError("File name cannot be empty")

            # Get all tables from the database
            tables = db.get_all(TableMetadata)

            # Find the requested table by name and validate file location parameters
            target_table = None
            for table in tables:
                if table.name == table_name:
                    # Validate that the location, document_library, and file match the table metadata
                    if table.location != location or table.document_library != document_library or table.file != file_name:
                        raise Tool.ExecutionError(
                            f"Invalid file location parameters for table '{table_name}'. Expected location: {table.location}, document_library: {table.document_library}, file: {table.file}"
                        )
                    target_table = table
                    break

            if not target_table:
                raise Tool.ExecutionError(f"Table '{table_name}' not found")

            # Get existing table data from the database
            table_data_list = db.get_all(TableRowData)

            # Find existing data for this table
            table_data = None
            for data in table_data_list:
                if data.table_id == target_table.id:
                    table_data = data
                    break

            # If no data exists for this table yet, create it
            if not table_data:
                table_data = TableRowData(table_id=target_table.id, table_name=target_table.name, rows=[])

            # Add the key column to the rightmost position in all rows
            for i, row in enumerate(table_data.rows):
                # If the key already exists, we need to move it to the rightmost position
                if key_column in row:
                    # Save the value and remove the key
                    value = row[key_column]
                    row.pop(key_column)
                    # Add it back (it will be at the end/rightmost position)
                    row[key_column] = value
                else:
                    # Simply add the key at the end (rightmost position)
                    row[key_column] = ""  # Add empty value for the new column

                # Log the operation
                print(f"Added key column '{key_column}' to the rightmost position in row {i}")

            # Update the table data in the database
            db.update(table_data)

            return AddKeyColumnToTableOutput()
        except Tool.ExecutionError:
            # Re-raise ExecutionError exceptions as they are already properly formatted
            raise
        except Exception as e:
            # Catch any other exceptions and convert them to ExecutionError
            error_message = f"Failed to add key column: {str(e)}"
            raise Tool.ExecutionError(error_message)

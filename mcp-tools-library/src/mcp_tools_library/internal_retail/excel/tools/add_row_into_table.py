"""Tool implementation for adding a row to an Excel table."""

from typing import Any, Dict, Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from mcp_core.utils.schema_utils import get_schema_without_refs
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.internal_retail.excel.models import TableMetadata, TableRowData
from mcp_tools_library.internal_retail.excel.utils import format_datetime, is_datetime_field


class AddRowIntoTableInput(BaseModel):
    """Input for add_row_into_table tool."""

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
    table: str = Field(..., description="Name of the table to which the row will be added.", examples=["Table1"])
    row: Dict[str, Any] = Field(..., description="Object containing column-value pairs for the new row.", examples=[{"ID": "201", "Name": "Jane Smith"}])
    datetime_format: Optional[str] = Field(None, description="Format for any datetime values in the row data.", examples=["MM/DD/YYYY HH:mm:ss"])


class AddRowIntoTableOutput(BaseModel):
    """Output for add_row_into_table tool."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        alias_generator=None,
        validate_assignment=True,
        serialization_alias_generator=lambda field_name: field_name.replace("_", "") if field_name.endswith("_") else field_name,
    )

    pass


class AddRowIntoTableTool(Tool):
    """Tool implementation for adding a row to an Excel table."""

    @property
    def name(self) -> str:
        return "add_row_into_table"

    @property
    def description(self) -> str:
        return "Adds a new row to an existing Excel table."

    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(AddRowIntoTableInput)

    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(AddRowIntoTableOutput)

    @property
    def request_model(self) -> Type[BaseModel]:
        return AddRowIntoTableInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return AddRowIntoTableOutput

    async def run(self, db: InMemoryDatabase, request: AddRowIntoTableInput) -> AddRowIntoTableOutput:
        """
        Adds a new row to an existing Excel table.

        Args:
            db: The in-memory database instance.
            request: The request containing row data and table information.

        Returns:
            An empty output object indicating success.

        Raises:
            Tool.ExecutionError: If the table is not found or the row cannot be added.
        """
        try:
            # Extract and validate arguments
            location = request.location
            document_library = request.document_library
            file_name = request.file
            table_name = request.table
            row_data = request.row
            datetime_format = request.datetime_format

            # Validate the location and file path
            if not location:
                raise Tool.ExecutionError("Location cannot be empty")
            if not document_library:
                raise Tool.ExecutionError("Document library cannot be empty")
            if not file_name:
                raise Tool.ExecutionError("File name cannot be empty")

            # Handle datetime formatting if specified
            if datetime_format:
                # Process any datetime values in the row data according to the specified format
                print(f"Using datetime format: {datetime_format}")

                # Find any datetime-like fields and apply the formatting
                for key, value in row_data.items():
                    if isinstance(value, str) and is_datetime_field(key):
                        print(f"Applying format {datetime_format} to field {key}")
                        # Actually format the datetime value
                        row_data[key] = format_datetime(value, datetime_format)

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
            table_data_list = [data for data in table_data_list if data.table_id == target_table.id]

            # Find existing data for this table
            table_data = None
            if table_data_list:
                table_data = table_data_list[0]

            # If no data exists for this table yet, create it
            if not table_data:
                table_data = TableRowData(table_id=target_table.id, table_name=target_table.name, rows=[])
                db.create(table_data)

            # Add the new row
            table_data.rows.append(row_data)

            # Update the table data in the database
            db.update(table_data)

            # Return an empty output object
            return AddRowIntoTableOutput()
        except Tool.ExecutionError:
            # Re-raise ExecutionError exceptions as they are already properly formatted
            raise
        except Exception as e:
            # Catch any other exceptions and convert them to ExecutionError
            error_message = f"Failed to add row to table: {str(e)}"
            raise Tool.ExecutionError(error_message)

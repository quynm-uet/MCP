"""Tool implementation for updating a row in an Excel table."""

from typing import Any, Dict, Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from mcp_core.utils.schema_utils import get_schema_without_refs
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.internal_retail.excel.models import TableMetadata, TableRowData
from mcp_tools_library.internal_retail.excel.utils import format_datetime, is_datetime_field


class UpdateRowInput(BaseModel):
    """Input for update_row tool."""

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
    table: str = Field(..., description="Name of the table containing the row to update.", examples=["Table1"])
    key_column: str = Field(..., description="Name of the key column used to locate the row.", examples=["ID"])
    key_value: str = Field(..., description="Value in the key column identifying the row to update.", examples=["201"])
    item_properties: Dict[str, Any] = Field(..., description="Object containing new property values for the row.", examples=[{"Name": "John Doe", "Amount": 100}])
    datetime_format: Optional[str] = Field(None, description="Format for any datetime values in the updated data.", examples=["MM/DD/YYYY HH:mm:ss"])


class UpdateRowOutput(BaseModel):
    """Output for update_row tool."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        alias_generator=None,
        validate_assignment=True,
        serialization_alias_generator=lambda field_name: field_name.replace("_", "") if field_name.endswith("_") else field_name,
    )

    pass


class UpdateRowTool(Tool):
    """Tool implementation for updating a row in an Excel table."""

    @property
    def name(self) -> str:
        return "update_row"

    @property
    def description(self) -> str:
        return "Updates a specific row in an Excel table using a key column value."

    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(UpdateRowInput)

    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(UpdateRowOutput)

    @property
    def request_model(self) -> Type[BaseModel]:
        return UpdateRowInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return UpdateRowOutput

    async def run(self, db: InMemoryDatabase, request: UpdateRowInput) -> UpdateRowOutput:
        """
        Updates a specific row in an Excel table using a key column value.

        Args:
            db: The in-memory database instance.
            request: The request containing update parameters.

        Returns:
            An empty output object indicating success.

        Raises:
            Tool.ExecutionError: If the table or row is not found, or the update fails.
        """
        try:
            # Extract and validate arguments from request
            location = request.location
            document_library = request.document_library
            file_name = request.file
            table_name = request.table
            key_column = request.key_column
            key_value = request.key_value
            item_properties = request.item_properties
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
                # Process any datetime values according to the specified format
                print(f"Using datetime format for update: {datetime_format}")

                # Find any datetime-like fields and apply the formatting
                for key, value in item_properties.items():
                    if isinstance(value, str) and is_datetime_field(key):
                        print(f"Applying format {datetime_format} to field {key}")
                        # Actually format the datetime value
                        item_properties[key] = format_datetime(value, datetime_format)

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

            if not table_data or not table_data.rows:
                raise Tool.ExecutionError(f"No data found for table '{table_name}'")

            # Find the row with the matching key value
            found = False
            for i, row in enumerate(table_data.rows):
                if key_column in row and str(row[key_column]) == str(key_value):
                    # Update the row with the new properties
                    for prop_name, prop_value in item_properties.items():
                        row[prop_name] = prop_value

                    found = True
                    break

            if not found:
                raise Tool.ExecutionError(f"Row with {key_column}='{key_value}' not found in table '{table_name}'")

            # Update the table data in the database
            db.update(table_data)

            return UpdateRowOutput()
        except Tool.ExecutionError:
            # Re-raise ExecutionError exceptions as they are already properly formatted
            raise
        except Exception as e:
            # Catch any other exceptions and convert them to ExecutionError
            error_message = f"Failed to update row: {str(e)}"
            raise Tool.ExecutionError(error_message)

"""Tool implementation for getting tables from an Excel file."""

from typing import Any, Dict, List, Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from mcp_core.utils.schema_utils import get_schema_without_refs
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.internal_retail.excel.models import SensitivityLabelMetadata, Table, TableMetadata


class GetTablesInput(BaseModel):
    """Input for get_tables tool."""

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
    extract_sensitivity_label: Optional[bool] = Field(False, description="Whether to extract sensitivity label Id for associated artefact.", examples=[False])
    sensitivity_label_metadata: Optional[bool] = Field(False, description="Whether to fetch sensitivity label metadata for associated LabelId.", examples=[False])


class GetTablesOutput(BaseModel):
    """Output for get_tables tool."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        alias_generator=None,
        validate_assignment=True,
        serialization_alias_generator=lambda field_name: field_name.replace("_", "") if field_name.endswith("_") else field_name,
    )

    value: List[Table] = Field(..., description="Array of tables present in the workbook, with metadata for each.")
    sensitivity_label_info: Optional[List[SensitivityLabelMetadata]] = Field(None, description="Array of sensitivity label metadata for associated tables.")


class GetTablesTool(Tool):
    """Tool implementation for retrieving tables from an Excel file."""

    @property
    def name(self) -> str:
        return "get_tables"

    @property
    def description(self) -> str:
        return "Retrieves all tables from an Excel file."

    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(GetTablesInput)

    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(GetTablesOutput)

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetTablesInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetTablesOutput

    async def run(self, db: InMemoryDatabase, request: GetTablesInput) -> GetTablesOutput:
        """Retrieve all tables from an Excel file with optional sensitivity labels."""
        try:
            # Extract and validate all arguments
            location = request.location
            document_library = request.document_library
            file_name = request.file
            extract_sensitivity_label = request.extract_sensitivity_label
            sensitivity_label_metadata = request.sensitivity_label_metadata

            # Validate the location and file path
            if not location:
                raise Tool.ExecutionError("Location cannot be empty")
            if not document_library:
                raise Tool.ExecutionError("Document library cannot be empty")
            if not file_name:
                raise Tool.ExecutionError("File name cannot be empty")

            # Get all tables from the database
            table_metadata_list = db.get_all(TableMetadata)

            # Filter tables based on file location parameters
            matching_metadata_list = []
            for metadata in table_metadata_list:
                if metadata.location == location and metadata.document_library == document_library and metadata.file == file_name:
                    matching_metadata_list.append(metadata)

            # If no tables match the provided location parameters, raise an error
            if not matching_metadata_list:
                raise Tool.ExecutionError(f"No tables found with location: {location}, document_library: {document_library}, file: {file_name}")

            # Handle sensitivity labels if requested
            sensitivity_labels = None
            if extract_sensitivity_label:
                print("Extracting sensitivity labels for all tables")

                # Import these classes here to avoid scope issues
                from mcp_tools_library.internal_retail.excel.models import SensitivityLabelMetadata, Table

                # Get sensitivity labels from database
                all_labels = db.get_all(SensitivityLabelMetadata)

                # If no labels found, throw an error
                if not all_labels:
                    raise Tool.ExecutionError("No sensitivity labels found in the database")

                # Initialize sensitivity_labels as an empty list
                sensitivity_labels = []

                # Get all table objects from database
                all_tables = db.get_all(Table)

                # Filter tables based on metadata matching criteria
                tables = []
                for table in all_tables:
                    # Find corresponding metadata that matches our filter criteria
                    matching_metadata = None
                    for meta in matching_metadata_list:
                        if meta.id == table.id:
                            matching_metadata = meta
                            break

                    if matching_metadata:
                        tables.append(table)

                # If no tables remain after filtering, raise an error
                if not tables:
                    raise Tool.ExecutionError(f"No tables found with location: {location}, document_library: {document_library}, file: {file_name}")

                # Assign labels to tables
                for i, table in enumerate(tables):
                    # Cycle through available labels
                    label_index = i % len(all_labels)

                    if sensitivity_label_metadata:
                        # Include full label metadata
                        sensitivity_labels.append(all_labels[label_index])
            else:
                # Import Table class here to avoid scope issues
                from mcp_tools_library.internal_retail.excel.models import Table

                # When not extracting sensitivity labels, just get tables from database
                all_tables = db.get_all(Table)

                # Filter tables based on metadata matching criteria
                tables = []
                for table in all_tables:
                    # Find corresponding metadata that matches our filter criteria
                    matching_metadata = None
                    for meta in matching_metadata_list:
                        if meta.id == table.id:
                            matching_metadata = meta
                            break

                    if matching_metadata:
                        tables.append(table)

                # If no tables remain after filtering, raise an error
                if not tables:
                    raise Tool.ExecutionError(f"No tables found with location: {location}, document_library: {document_library}, file: {file_name}")

            # Return the models directly, not as dictionaries
            return GetTablesOutput(value=tables, sensitivity_label_info=sensitivity_labels)
        except Tool.ExecutionError:
            # Re-raise ExecutionError exceptions as they are already properly formatted
            raise
        except Exception as e:
            # Catch any other exceptions and convert them to ExecutionError
            error_message = f"Failed to retrieve tables: {str(e)}"
            raise Tool.ExecutionError(error_message)

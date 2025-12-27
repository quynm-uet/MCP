"""Data models for Excel Online (Business) MCP server."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class TableSortRestrictionsMetadata(BaseModel):
    """Metadata for a table (sort restrictions)"""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        alias_generator=None,
        validate_assignment=True,
        serialization_alias_generator=lambda field_name: field_name.replace("_", "") if field_name.endswith("_") else field_name,
    )

    sortable: bool = Field(..., description="Indicates whether this table has sortable columns")
    unsortable_properties: List[str] = Field(..., description="List of unsortable properties")
    ascending_only_properties: List[str] = Field(..., description="List of properties which support ascending order only")


class TableFilterRestrictionsMetadata(BaseModel):
    """Metadata for a table (filter restrictions)"""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        alias_generator=None,
        validate_assignment=True,
        serialization_alias_generator=lambda field_name: field_name.replace("_", "") if field_name.endswith("_") else field_name,
    )

    filterable: bool = Field(..., description="Indicates whether this table has filterable columns")
    non_filterable_properties: List[str] = Field(..., description="List of non filterable properties")
    required_properties: List[str] = Field(..., description="List of required properties")


class TableSelectRestrictionsMetadata(BaseModel):
    """Metadata for a table (select restrictions)"""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        alias_generator=None,
        validate_assignment=True,
        serialization_alias_generator=lambda field_name: field_name.replace("_", "") if field_name.endswith("_") else field_name,
    )

    selectable: bool = Field(..., description="Indicates whether this table has selectable columns")


class TableCapabilitiesMetadata(BaseModel):
    """Metadata for a table (capabilities)"""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        alias_generator=None,
        validate_assignment=True,
        serialization_alias_generator=lambda field_name: field_name.replace("_", "") if field_name.endswith("_") else field_name,
    )

    sort_restrictions: TableSortRestrictionsMetadata = Field(..., description="Metadata for a table (sort restrictions)")
    filter_restrictions: TableFilterRestrictionsMetadata = Field(..., description="Metadata for a table (filter restrictions)")
    select_restrictions: TableSelectRestrictionsMetadata = Field(..., description="Metadata for a table (select restrictions)")
    is_only_server_pagable: bool = Field(..., description="Server paging restrictions")
    filter_function_support: List[str] = Field(..., description="List of supported filter capabilities")
    server_paging_options: List[str] = Field(..., description="List of supported server-driven paging capabilities")


class TableMetadata(BaseModel):
    """Table metadata"""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        alias_generator=None,
        validate_assignment=True,
        serialization_alias_generator=lambda field_name: field_name.replace("_", "") if field_name.endswith("_") else field_name,
    )

    id: str = Field(..., description="Table Id.")
    name: str = Field(..., description="Table name")
    title: str = Field(..., description="Table title")
    x_ms_permission: str = Field(..., description="Table permission")
    x_ms_capabilities: TableCapabilitiesMetadata = Field(..., description="Metadata for a table (capabilities)")
    table_schema: Dict[str, Any] = Field(..., description="")
    referenced_entities: Dict[str, Any] = Field(..., description="")
    web_url: str = Field(..., description="Url link")
    location: str = Field(..., description="Location of the file")
    document_library: str = Field(..., description="Document library where the file is stored")
    file: str = Field(..., description="Excel file name")

    def get_id(self) -> str:
        """Return the ID of this table metadata."""
        return self.id


class TableRowData(BaseModel):
    """Model for storing table data (rows)."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        alias_generator=None,
        validate_assignment=True,
        serialization_alias_generator=lambda field_name: field_name.replace("_", "") if field_name.endswith("_") else field_name,
    )

    table_id: str = Field(..., description="ID of the table")
    table_name: str = Field(..., description="Name of the table")
    rows: List[Dict[str, Any]] = Field(default_factory=list, description="Rows of data in the table")

    def get_id(self) -> str:
        """Return the ID of this table row data."""
        return self.table_id


class SensitivityLabelMetadata(BaseModel):
    """Metadata about a Sensitivity Label."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        alias_generator=None,
        validate_assignment=True,
        serialization_alias_generator=lambda field_name: field_name.replace("_", "") if field_name.endswith("_") else field_name,
    )

    sensitivity_label_id: str = Field(..., description="SensitivityLabel Id.")
    name: str = Field(..., description="SensitivityLabel name.")
    display_name: str = Field(..., description="SensitivityLabel displayName info")
    tooltip: str = Field(..., description="SensitivityLabel details on tooltip.")
    priority: int = Field(..., description="SensitivityLabel priority.")
    color: str = Field(..., description="SensitivityLabel color.")
    is_encrypted: bool = Field(..., description="is SensitivityLabel Encrypted.")
    is_enabled: bool = Field(..., description="Whether SensitivityLabel is Enabled.")
    is_parent: bool = Field(..., description="Whether SensitivityLabel is Parent.")
    parent_sensitivity_label_id: str = Field(..., description="Parent SensitivityLabel Id.")

    def get_id(self) -> str:
        """Return the ID of this sensitivity label."""
        return self.sensitivity_label_id


class Table(BaseModel):
    """Table information."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        alias_generator=None,
        validate_assignment=True,
        serialization_alias_generator=lambda field_name: field_name.replace("_", "") if field_name.endswith("_") else field_name,
    )

    id: str = Field(..., description="Table Id.")
    name: str = Field(..., description="Table name.")
    show_banded_columns: bool = Field(..., description="Show banded columns.")
    highlight_first_column: bool = Field(..., description="Highlight first column.")
    highlight_last_column: bool = Field(..., description="Highlight last column.")
    show_banded_rows: bool = Field(..., description="Show banded rows.")
    show_filter_button: bool = Field(..., description="Show filter button.")
    show_headers: bool = Field(..., description="Show headers.")
    show_totals: bool = Field(..., description="Show totals.")
    style: str = Field(..., description="Table style.")

    def get_id(self) -> str:
        """Return the ID of this table."""
        return self.id

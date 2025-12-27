"""Tool for retrieving a single item from an Azure table by unique identifier."""

from typing import Dict, Optional, Type, Union

from mcp_core import InMemoryDatabase, Tool
from pydantic import BaseModel, ConfigDict, Field

from ..models import Device, Group, GroupMembership, License, Mfastatu, TableName, User


class GetItemInput(BaseModel):
    """Input model for GetItem tool."""

    model_config = ConfigDict(extra="forbid")

    table: TableName = Field(
        ...,
        description="Target table name.",
        examples=[TableName.USERS],
    )
    id: str = Field(
        ...,
        description="Unique identifier of the record.",
        examples=["USER-00123"],
    )
    select: Optional[list[str]] = Field(
        None,
        description="Optional list of columns to return.",
        examples=[["email", "title", "department", "teams_id"]],
    )


class GetItemOutput(BaseModel):
    """Output model for GetItem tool."""

    model_config = ConfigDict(extra="allow")

    item: Dict[str, Union[str, int, float, bool, None, list, dict]] = Field(
        ...,
        description="The retrieved item.",
        examples=[
            {
                "user_id": "USER-00123",
                "email": "user@example.com",
                "title": "Analyst",
                "department": "Technology",
                "teams_id": "19:abc123",
            }
        ],
    )


class GetItemTool(Tool):
    """Tool for retrieving a single item from an Azure table."""

    # Table name to model class mapping
    TABLE_MODELS = {
        "Users": User,
        "MFAStatus": Mfastatu,
        "Groups": Group,
        "GroupMemberships": GroupMembership,
        "Licenses": License,
        "Devices": Device,
    }

    # Table name to primary key field mapping
    TABLE_PRIMARY_KEYS = {
        "Users": "user_id",
        "MFAStatus": "user_id",
        "Groups": "group_id",
        "GroupMemberships": None,  # Composite key
        "Licenses": "user_id",
        "Devices": "device_id",
    }

    @property
    def name(self) -> str:
        return "get_item"

    @property
    def description(self) -> str:
        return "Retrieve a single item from a table by unique identifier."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetItemInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetItemOutput

    async def run(self, db: InMemoryDatabase, request: GetItemInput) -> GetItemOutput:
        """Execute the tool to retrieve a single item by ID."""
        try:
            # Get table name value from enum
            table_name = request.table.value

            # Validate table name
            if table_name not in self.TABLE_MODELS:
                raise Tool.ExecutionError(
                    f"Table '{table_name}' does not exist. "
                    f"Available tables: {', '.join(self.TABLE_MODELS.keys())}"
                )

            # Get the model class and primary key field
            model_class = self.TABLE_MODELS[table_name]
            primary_key = self.TABLE_PRIMARY_KEYS[table_name]

            # Get all records for this table
            collection = db.get_all(model_class)

            # Find the item by ID
            item = None
            if table_name == "GroupMemberships":
                # Special handling for composite key
                for membership in collection:
                    if membership.get_id() == request.id:
                        item = membership.model_dump()
                        break
            else:
                # Standard single primary key lookup
                for entity in collection:
                    if getattr(entity, primary_key) == request.id:
                        item = entity.model_dump()
                        break

            if item is None:
                raise Tool.ExecutionError(
                    f"Item with ID '{request.id}' not found in table '{table_name}'"
                )

            # Apply select filter if provided
            if request.select:
                # Always include the primary key
                if table_name == "GroupMemberships":
                    # For composite keys, include both
                    required_fields = ["group_id", "user_id"]
                else:
                    required_fields = [primary_key]

                selected_fields = set(request.select + required_fields)
                item = {k: v for k, v in item.items() if k in selected_fields}

            return GetItemOutput(item=item)

        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to retrieve item: {str(e)}")

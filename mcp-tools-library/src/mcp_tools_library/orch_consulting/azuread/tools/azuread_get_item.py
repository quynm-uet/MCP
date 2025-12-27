"""Tool for retrieving a single Azure AD record by ID."""

from typing import Type, Union

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import User, Device, GroupMembership


class AzureadGetItemInput(BaseModel):
    """Input schema for azuread_get_item."""
    
    table: str = Field(..., description="Target table name: Users, Devices, or GroupMemberships", examples=["Users"])
    id: str = Field(..., description="Unique identifier (for GroupMemberships: group_id+upn)", examples=["user-12345-abcd"])


class AzureadGetItemOutput(BaseModel):
    """Output schema for azuread_get_item - returns item as is."""
    
    model_config = ConfigDict(extra='forbid')
    
    item: Union[User, Device, GroupMembership] = Field(..., description="The retrieved item")


# Type alias for item result
AzureADItem = Union[User, Device, GroupMembership]


# Mapping of table names to model classes
TABLE_MODELS = {
    "Users": User,
    "Devices": Device,
    "GroupMemberships": GroupMembership,
}


class AzureadGetItem(Tool):
    """Retrieve a single record from a specified Azure AD table by unique identifier."""
    
    @property
    def name(self) -> str:
        return "get_item"
    
    @property
    def description(self) -> str:
        return "Retrieve a single record from Azure AD table by ID"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return AzureadGetItemInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return AzureadGetItemOutput
    
    async def run(self, db: InMemoryDatabase, request: AzureadGetItemInput) -> AzureadGetItemOutput:
        """Execute the tool to get a single item."""
        # Validate table name
        if request.table not in TABLE_MODELS:
            raise Tool.ExecutionError(
                f"Invalid table name: {request.table}. "
                f"Must be one of: {', '.join(TABLE_MODELS.keys())}"
            )
        
        # Get model class for the table
        model_class = TABLE_MODELS[request.table]
        
        # Get all items of this type
        all_items = db.get_all(model_class)
        
        # Find item by ID
        for item in all_items:
            if item.get_id() == request.id:
                # Return item as is
                return AzureadGetItemOutput(item=item)
        
        # Item not found
        raise Tool.ExecutionError(
            f"Item with id '{request.id}' not found in table '{request.table}'"
        )

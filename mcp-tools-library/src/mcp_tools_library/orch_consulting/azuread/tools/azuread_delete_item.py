"""Tool for deleting an Azure AD record."""

from typing import Type

from pydantic import BaseModel, Field

from mcp_core import Tool, InMemoryDatabase
from ..models import User, Device, GroupMembership


class AzureadDeleteItemInput(BaseModel):
    """Input schema for azuread_delete_item."""
    
    table: str = Field(..., description="Target table name: Users, Devices, or GroupMemberships", examples=["Users"])
    id: str = Field(..., description="Unique identifier to delete (for GroupMemberships: group_id+upn)", examples=["user-12345-abcd"])


class AzureadDeleteItemOutput(BaseModel):
    """Output schema for azuread_delete_item."""
    
    success: bool = Field(..., description="Whether the deletion was successful")


# Mapping of table names to model classes
TABLE_MODELS = {
    "Users": User,
    "Devices": Device,
    "GroupMemberships": GroupMembership,
}


class AzureadDeleteItem(Tool):
    """Delete a record from a specified Azure AD table."""
    
    @property
    def name(self) -> str:
        return "delete_item"
    
    @property
    def description(self) -> str:
        return "Delete a record from Azure AD table"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return AzureadDeleteItemInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return AzureadDeleteItemOutput
    
    async def run(self, db: InMemoryDatabase, request: AzureadDeleteItemInput) -> AzureadDeleteItemOutput:
        """Execute the tool to delete an item."""
        # Validate table name
        if request.table not in TABLE_MODELS:
            raise Tool.ExecutionError(
                f"Invalid table name: {request.table}. "
                f"Must be one of: {', '.join(TABLE_MODELS.keys())}"
            )
        
        # Get model class for the table
        model_class = TABLE_MODELS[request.table]
        
        # Find the item to delete
        all_items = db.get_all(model_class)
        item_to_delete = None
        
        for item in all_items:
            if item.get_id() == request.id:
                item_to_delete = item
                break
        
        if item_to_delete is None:
            raise Tool.ExecutionError(
                f"Item with id '{request.id}' not found in table '{request.table}'"
            )
        
        # Delete from database
        db.delete(item_to_delete)
        
        return AzureadDeleteItemOutput(success=True)
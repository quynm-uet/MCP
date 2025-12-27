"""Tool for updating an existing Azure AD record."""

from typing import Type, Dict, Union

from pydantic import BaseModel, Field

from mcp_core import Tool, InMemoryDatabase
from ..models import User, Device, GroupMembership


class AzureadUpdateItemInput(BaseModel):
    """Input schema for azuread_update_item."""
    
    table: str = Field(..., description="Target table name: Users, Devices, or GroupMemberships", examples=["Users"])
    id: str = Field(..., description="Unique identifier of the record to update", examples=["user-12345-abcd"])
    item: Dict[str, Union[str, bool, int, None]] = Field(
        ...,
        description="Fields to update with new values",
        examples=[{"displayName": "John Doe"}]
    )


class AzureadUpdateItemOutput(BaseModel):
    """Output schema for azuread_update_item."""
    
    success: bool = Field(..., description="Whether the update was successful")


# Mapping of table names to model classes
TABLE_MODELS = {
    "Users": User,
    "Devices": Device,
    "GroupMemberships": GroupMembership,
}


class AzureadUpdateItem(Tool):
    """Update one or more fields in an existing Azure AD record."""
    
    @property
    def name(self) -> str:
        return "update_item"
    
    @property
    def description(self) -> str:
        return "Update fields in an existing Azure AD record"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return AzureadUpdateItemInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return AzureadUpdateItemOutput
    
    async def run(self, db: InMemoryDatabase, request: AzureadUpdateItemInput) -> AzureadUpdateItemOutput:
        """Execute the tool to update an item."""
        # Validate table name
        if request.table not in TABLE_MODELS:
            raise Tool.ExecutionError(
                f"Invalid table name: {request.table}. "
                f"Must be one of: {', '.join(TABLE_MODELS.keys())}"
            )
        
        # Get model class for the table
        model_class = TABLE_MODELS[request.table]
        
        # Find the item to update
        all_items = db.get_all(model_class)
        item_to_update = None
        
        for item in all_items:
            if item.get_id() == request.id:
                item_to_update = item
                break
        
        if item_to_update is None:
            raise Tool.ExecutionError(
                f"Item with id '{request.id}' not found in table '{request.table}'"
            )
        
        # Update the item with new values
        updated_data = item_to_update.model_dump()
        updated_data.update(request.item)
        
        try:
            updated_item = model_class(**updated_data)
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to update item: {str(e)}")
        
        # Update in database
        db.update(updated_item)
        
        return AzureadUpdateItemOutput(success=True)

"""Tool for creating a new Azure AD record."""

from typing import Type, Dict, Union

from pydantic import BaseModel, Field

from mcp_core import Tool, InMemoryDatabase
from ..models import User, Device, GroupMembership


class AzureadCreateItemInput(BaseModel):
    """Input schema for azuread_create_item."""
    
    table: str = Field(..., description="Target table name: Users, Devices, or GroupMemberships", examples=["Users"])
    item: Dict[str, Union[str, bool, int, None]] = Field(
        ...,
        description="Fields for the new record",
        examples=[{"displayName": "John Doe"}]
    )


class AzureadCreateItemOutput(BaseModel):
    """Output schema for azuread_create_item."""
    
    id: str = Field(..., description="Unique identifier of the created item")


# Mapping of table names to model classes
TABLE_MODELS = {
    "Users": User,
    "Devices": Device,
    "GroupMemberships": GroupMembership,
}


class AzureadCreateItem(Tool):
    """Create a new record in a specified Azure AD table."""
    
    @property
    def name(self) -> str:
        return "create_item"
    
    @property
    def description(self) -> str:
        return "Create a new record in Azure AD table"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return AzureadCreateItemInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return AzureadCreateItemOutput
    
    async def run(self, db: InMemoryDatabase, request: AzureadCreateItemInput) -> AzureadCreateItemOutput:
        """Execute the tool to create a new item."""
        # Validate table name
        if request.table not in TABLE_MODELS:
            raise Tool.ExecutionError(
                f"Invalid table name: {request.table}. "
                f"Must be one of: {', '.join(TABLE_MODELS.keys())}"
            )
        
        # Get model class for the table
        model_class = TABLE_MODELS[request.table]
        
        # Create the new item from item
        try:
            new_item = model_class(**request.item)
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to create item: {str(e)}")
        
        # Check for duplicates
        all_items = db.get_all(model_class)
        item_id = new_item.get_id()
        
        for existing_item in all_items:
            if existing_item.get_id() == item_id:
                raise Tool.ExecutionError(
                    f"Item with id '{item_id}' already exists in table '{request.table}'"
                )
        
        # Create the item in database
        db.create(new_item)
        
        return AzureadCreateItemOutput(id=item_id)
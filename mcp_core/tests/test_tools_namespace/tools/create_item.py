"""Test tool for creating items."""

from typing import Type
from pydantic import BaseModel, Field

from mcp_core.tool import Tool
from mcp_core.db.database import InMemoryDatabase
from ..models import TestItem


class CreateItemInput(BaseModel):
    """Input for creating a test item."""
    
    name: str = Field(..., description="Name of the item to create", examples=["Test Item"])
    value: int = Field(..., description="Numeric value for the item", examples=[42])


class CreateItemOutput(BaseModel):
    """Output from creating a test item."""
    
    success: bool = Field(..., description="Whether the creation was successful")
    item: TestItem | None = Field(None, description="The created item")
    error: str | None = Field(None, description="Error message if creation failed")


class CreateItemTool(Tool):
    """Tool for creating test items."""
    
    @property
    def name(self) -> str:
        return "create_item"
    
    @property
    def description(self) -> str:
        return "Create a new test item with the specified name and value."
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateItemInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return CreateItemOutput
    
    async def run(self, db: InMemoryDatabase, request: CreateItemInput) -> CreateItemOutput:
        """Create a new test item."""
        # Generate a simple ID based on the number of existing items
        existing_items = db.get_all(TestItem)
        item_id = f"ITEM-{len(existing_items) + 1:03d}"
        
        # Create the new item
        new_item = TestItem(
            id=item_id,
            name=request.name,
            value=request.value
        )
        
        # Save to database
        db.create(new_item)
        
        return CreateItemOutput(
            success=True,
            item=new_item
        )


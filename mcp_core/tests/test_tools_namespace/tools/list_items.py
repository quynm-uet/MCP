"""Test tool for listing items."""

from typing import Type, List
from pydantic import BaseModel, Field

from mcp_core.tool import Tool
from mcp_core.db.database import InMemoryDatabase
from ..models import TestItem


class ListItemsInput(BaseModel):
    """Input for listing test items."""
    
    min_value: int | None = Field(None, description="Minimum value filter", examples=[10])


class ListItemsOutput(BaseModel):
    """Output from listing test items."""
    
    success: bool = Field(..., description="Whether the operation was successful")
    items: List[TestItem] = Field(default_factory=list, description="List of test items")
    count: int = Field(..., description="Number of items returned")
    error: str | None = Field(None, description="Error message if operation failed")


class ListItemsTool(Tool):
    """Tool for listing test items."""
    
    @property
    def name(self) -> str:
        return "list_items"
    
    @property
    def description(self) -> str:
        return "List all test items, optionally filtered by minimum value."
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return ListItemsInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return ListItemsOutput
    
    async def run(self, db: InMemoryDatabase, request: ListItemsInput) -> ListItemsOutput:
        """List test items with optional filtering."""
        # Get all items from database
        all_items = db.get_all(TestItem)
        
        # Apply filter if specified
        if request.min_value is not None:
            filtered_items = [item for item in all_items if item.value >= request.min_value]
        else:
            filtered_items = all_items
        
        return ListItemsOutput(
            success=True,
            items=filtered_items,
            count=len(filtered_items)
        )


"""Update one or more fields for a record in a table.

Updates an existing item. Identify the target via 'id' (primary key) or 'filter'. 
Provide only the fields to update in 'item' object. Typically used for correcting 
metric values or updating notes on financial records (e.g., restatements).
"""

from typing import Optional, Type, Dict, Union
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import ClientPerformance, ClientFinancials


class UpdateItemInput(BaseModel):
    """Input model for update_item tool."""
    
    table: str = Field(..., description="Target table name", examples=["ClientFinancials"])
    id: Optional[str] = Field(None, description="Unique identifier of the record (alternative to 'filter')", examples=["FIN-00123"])
    filter: Optional[Dict[str, str]] = Field(
        None,
        description="Filter identifying the record to update (alternative to 'id')",
        examples=[{"account_id": "ACC-00123"}, {"metric": "Revenue"}]
    )
    item: Dict[str, Union[str, int, float, bool, None]] = Field(
        ...,
        description="Fields to update on the record",
        examples=[{"metric_value": 50000.0}, {"notes": "Updated Q4 forecast"}]
    )


class UpdateItemOutput(BaseModel):
    """Output model for update_item tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    success: bool = Field(..., description="Whether the update was successful")


class UpdateItem(Tool):
    """Update one or more fields for a record in a table."""
    
    @property
    def name(self) -> str:
        return "update_item"
    
    @property
    def description(self) -> str:
        return "Update one or more fields for a record in a table"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return UpdateItemInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return UpdateItemOutput
    
    async def run(self, db: InMemoryDatabase, request: UpdateItemInput) -> UpdateItemOutput:
        """Execute the tool logic."""
        # Validate that either id or filter is provided, but not both
        if not request.id and not request.filter:
            raise Tool.ExecutionError("Either 'id' or 'filter' must be provided")
        
        if request.id and request.filter:
            raise Tool.ExecutionError("Cannot provide both 'id' and 'filter' - choose one")
        
        # Determine which model to use based on table name
        if request.table == "ClientPerformance":
            model_class = ClientPerformance
        elif request.table == "ClientFinancials":
            model_class = ClientFinancials
        else:
            raise Tool.ExecutionError(f"Unknown table: {request.table}")
        
        # Get all items of this type
        all_items = db.get_all(model_class)
        
        # Find the item to update
        target_item = None
        if request.id:
            # Search by primary key
            for item in all_items:
                if item.get_id() == request.id:
                    target_item = item
                    break
        else:
            # Search by filter criteria
            for item in all_items:
                match = True
                for key, value in request.filter.items():
                    item_value = getattr(item, key, None)
                    # Handle enum comparison
                    if hasattr(item_value, 'value'):
                        item_value = item_value.value
                    if item_value != value:
                        match = False
                        break
                if match:
                    target_item = item
                    break
        
        if not target_item:
            criteria = f"id={request.id}" if request.id else f"filter={request.filter}"
            raise Tool.ExecutionError(f"No item found in {request.table} with {criteria}")
        
        # Update the item fields
        item_dict = target_item.model_dump()
        for key, value in request.item.items():
            if key in item_dict:
                item_dict[key] = value
        
        # Create updated instance and save to database
        updated_item = model_class(**item_dict)
        db.update(updated_item)
        
        return UpdateItemOutput(success=True)

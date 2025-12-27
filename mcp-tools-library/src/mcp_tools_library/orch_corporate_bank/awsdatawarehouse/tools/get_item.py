"""Retrieve a single item from a table by unique identifier or filter.

Reads one record from a specified table by its unique id or by a simple filter. 
Optionally limit returned columns using 'select'. Use this when you expect exactly 
one result (e.g., lookup by primary key).
"""

from typing import Optional, Type, List, Dict, Union
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import ClientPerformance, ClientFinancials


class GetItemInput(BaseModel):
    """Input model for get_item tool."""
    
    table: str = Field(..., description="Target table name", examples=["ClientPerformance"])
    id: Optional[str] = Field(None, description="Unique identifier of the record (primary key)", examples=["PERF-00123"])
    filter: Optional[Dict[str, str]] = Field(None, description="Filter object for finding a single record", examples=[{"account_id": "ACC-00123"}, {"metric": "Revenue"}])
    select: Optional[List[str]] = Field(None, description="Optional list of columns to return", examples=[["account_id", "metric_value"], ["metric", "notes"]])


class GetItemOutput(BaseModel):
    """Output model for get_item tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    item: Dict[str, Union[str, int, float, bool, None]] = Field(..., description="The retrieved item")


class GetItem(Tool):
    """Retrieve a single item from a table by unique identifier or filter."""
    
    @property
    def name(self) -> str:
        return "get_item"
    
    @property
    def description(self) -> str:
        return "Retrieve a single item from a table by unique identifier or filter"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return GetItemInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return GetItemOutput
    
    async def run(self, db: InMemoryDatabase, request: GetItemInput) -> GetItemOutput:
        """Execute the tool logic."""
        # Determine which model to use based on table name
        if request.table == "ClientPerformance":
            model_class = ClientPerformance
        elif request.table == "ClientFinancials":
            model_class = ClientFinancials
        else:
            raise Tool.ExecutionError(f"Unknown table: {request.table}")
        
        # Get all items of this type
        all_items = db.get_all(model_class)
        
        # Filter by id or filter
        if request.id:
            # Search by primary key
            items = [item for item in all_items if item.get_id() == request.id]
        elif request.filter:
            # Search by filter criteria
            items = []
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
                    items.append(item)
        else:
            raise Tool.ExecutionError("Either 'id' or 'filter' must be provided")
        
        if not items:
            raise Tool.ExecutionError(f"No item found in {request.table} with specified criteria")
        
        if len(items) > 1:
            raise Tool.ExecutionError(f"Multiple items found in {request.table} with specified criteria. Use get_items for multiple results.")
        
        # Convert to dict
        item_dict = items[0].model_dump()
        
        # Apply select if provided
        if request.select:
            item_dict = {k: v for k, v in item_dict.items() if k in request.select}
        
        return GetItemOutput(item=item_dict)

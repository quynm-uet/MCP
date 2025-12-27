"""Query items from a table using filters.

Returns a list of records from the specified table. Supports flexible filtering by account, 
reporting period, metric type, and product. Commonly used for retrieving client performance 
metrics, financial data for YoY comparisons, and portfolio-level aggregations.
"""

from typing import Optional, Type, List, Dict, Union
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import ClientPerformance, ClientFinancials


class GetItemsInput(BaseModel):
    """Input model for get_items tool."""
    
    table: str = Field(..., description="Target table name", examples=["ClientPerformance"])
    filter: Optional[Dict[str, Union[str, List[str]]]] = Field(
        None,
        description="Filter object; supports equality, list of values for fields like account_id or metric",
        examples=[{"account_id": "ACC-001"}, {"metric": "Revenue"}]
    )
    select: Optional[List[str]] = Field(
        None,
        description="Optional list of columns to return",
        examples=[["performance_id", "account_id", "metric_value"]]
    )
    top: Optional[int] = Field(
        None,
        alias="$top",
        description="Maximum number of items to return (max 1000)",
        ge=1,
        le=1000,
        examples=[50, 100]
    )
    orderby: Optional[str] = Field(
        None,
        alias="$orderby", 
        description="Ordering expression (field name and 'asc' or 'desc')",
        examples=["metric_value desc"]
    )
    
    model_config = ConfigDict(populate_by_name=True)


class GetItemsOutput(BaseModel):
    """Output model for get_items tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    items: List[Dict[str, Union[str, int, float, bool, None]]] = Field(
        ..., 
        description="Array of matching items"
    )


class GetItems(Tool):
    """Query items from a table using filters."""
    
    @property
    def name(self) -> str:
        return "get_items"
    
    @property
    def description(self) -> str:
        return "Query items from a table using filters"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return GetItemsInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return GetItemsOutput
    
    async def run(self, db: InMemoryDatabase, request: GetItemsInput) -> GetItemsOutput:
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
        
        # Apply filtering
        filtered_items = all_items
        if request.filter:
            filtered_items = []
            for item in all_items:
                match = True
                for key, value in request.filter.items():
                    item_value = getattr(item, key, None)
                    # Handle enum comparison
                    if hasattr(item_value, 'value'):
                        item_value = item_value.value
                    
                    # Handle list of values (IN operator)
                    if isinstance(value, list):
                        if item_value not in value:
                            match = False
                            break
                    # Handle single value equality
                    else:
                        if item_value != value:
                            match = False
                            break
                if match:
                    filtered_items.append(item)
        
        # Apply ordering
        if request.orderby:
            parts = request.orderby.split()
            if len(parts) >= 1:
                field = parts[0]
                descending = len(parts) > 1 and parts[1].lower() == 'desc'
                
                try:
                    # Try to convert to numeric for proper sorting if possible
                    def sort_key(x):
                        value = getattr(x, field, '')
                        # Try numeric conversion for proper number sorting
                        try:
                            return float(value) if value else 0
                        except (ValueError, TypeError):
                            return value
                    
                    filtered_items = sorted(
                        filtered_items,
                        key=sort_key,
                        reverse=descending
                    )
                except Exception as e:
                    raise Tool.ExecutionError(f"Failed to order by '{field}': {str(e)}")
        
        # Apply top limit
        top = request.top or 1000
        top = min(top, 1000)  # Enforce max 1000
        filtered_items = filtered_items[:top]
        
        # Convert to dicts
        result_items = [item.model_dump() for item in filtered_items]
        
        # Apply field selection
        if request.select:
            # Always include primary keys in select results
            primary_keys = []
            if request.table == "ClientPerformance":
                primary_keys = ["performance_id"]
            elif request.table == "ClientFinancials":
                primary_keys = ["financial_id"]
            
            fields = set(request.select + primary_keys)
            result_items = [
                {k: v for k, v in item.items() if k in fields}
                for item in result_items
            ]
        
        return GetItemsOutput(items=result_items)

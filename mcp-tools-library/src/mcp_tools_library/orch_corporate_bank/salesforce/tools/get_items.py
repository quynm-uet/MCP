"""Query items from a table using filters.

Returns a list of records from the specified table. Supports flexible filtering, 
optional projection via 'select', ordering, and pagination.
"""

from typing import Optional, Type, List, Dict, Union
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import Account, ClientContact, Employee, ClientMeeting, ActionItem, Prospect


class GetItemsInput(BaseModel):
    """Input model for get_items tool."""
    
    model_config = ConfigDict(populate_by_name=True)
    
    table: str = Field(..., description="Target table name", examples=["Accounts"])
    filter: Optional[str] = Field(None, description="OData filter string", examples=["main_segment eq 'Technology'", "status eq 'Open'"])
    select: Optional[str] = Field(None, description="Comma-separated list of columns to return", examples=["account_id,legal_name"])
    top: Optional[int] = Field(None, alias="$top", description="Maximum number of items to return", examples=[50])
    orderby: Optional[str] = Field(None, alias="$orderby", description="Ordering expression", examples=["created_at desc"])


class GetItemsOutput(BaseModel):
    """Output model for get_items tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    items: List[Dict[str, Union[str, int, float, bool, None]]] = Field(..., description="Array of matching items")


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
        # Determine which model to use
        if request.table == "Accounts":
            model_class = Account
        elif request.table == "ClientContacts":
            model_class = ClientContact
        elif request.table == "Employees":
            model_class = Employee
        elif request.table == "ClientMeetings":
            model_class = ClientMeeting
        elif request.table == "ActionItems":
            model_class = ActionItem
        elif request.table == "Prospects":
            model_class = Prospect
        else:
            raise Tool.ExecutionError(f"Unknown table: {request.table}")
        
        # Get all items
        all_items = db.get_all(model_class)
        filtered_items = list(all_items)
        
        # Apply filter if provided (parse OData filter string)
        if request.filter:
            filtered_items = []
            try:
                # Format: "field eq 'value'" or "field eq value"
                parts = request.filter.split(" eq ")
                if len(parts) == 2:
                    field = parts[0].strip()
                    value = parts[1].strip().strip("'\"")
                    
                    for item in all_items:
                        item_value = getattr(item, field, None)
                        # Handle enum comparison
                        if hasattr(item_value, 'value'):
                            item_value = item_value.value
                        if str(item_value) == value:
                            filtered_items.append(item)
                else:
                    # If no eq operation, return all items
                    filtered_items = list(all_items)
            except Exception:
                # On parsing error, return all items
                filtered_items = list(all_items)
        
        # Apply orderby if provided
        if request.orderby:
            parts = request.orderby.split()
            field = parts[0]
            reverse = len(parts) > 1 and parts[1].lower() == "desc"
            try:
                filtered_items.sort(key=lambda x: getattr(x, field, ""), reverse=reverse)
            except Exception:
                pass  # Ignore sorting errors
        
        # Apply top if provided (limit)
        if request.top:
            filtered_items = filtered_items[:request.top]
        
        # Convert to dicts
        result = []
        for item in filtered_items:
            item_dict = item.model_dump()
            
            # Apply select if provided (parse comma-separated string)
            if request.select:
                select_fields = [f.strip() for f in request.select.split(',')]
                item_dict = {k: v for k, v in item_dict.items() if k in select_fields}
            
            result.append(item_dict)
        
        return GetItemsOutput(items=result)

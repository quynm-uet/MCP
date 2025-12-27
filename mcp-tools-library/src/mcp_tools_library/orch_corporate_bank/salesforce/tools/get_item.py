"""Retrieve a single item from a table by unique identifier or filter.

Reads one record from a specified table by its unique id or by a simple filter. 
Optionally limit returned columns using 'select'. Use this when you expect exactly 
one result (e.g., lookup by primary key).
"""

from typing import Optional, Type, List, Dict, Union
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import Account, ClientContact, Employee, ClientMeeting, ActionItem, Prospect


class GetItemInput(BaseModel):
    """Input model for get_item tool."""
    
    table: str = Field(..., description="Target table name", examples=["Accounts"])
    id: Optional[str] = Field(None, description="Unique identifier of the record (primary key)", examples=["ACC-00123"])
    filter: Optional[str] = Field(None, description="OData filter string for finding a single record", examples=["legal_name eq 'TechCorp'"])
    select: Optional[str] = Field(None, description="Comma-separated list of columns to return", examples=["account_id,legal_name"])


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
        
        # Get all items of this type
        all_items = db.get_all(model_class)
        
        # Filter by id or filter
        if request.id:
            # Search by primary key
            items = [item for item in all_items if item.get_id() == request.id]
        elif request.filter:
            # Parse OData filter string (simple eq operations)
            # Format: "field eq 'value'" or "field eq value"
            items = []
            try:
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
                            items.append(item)
            except Exception:
                raise Tool.ExecutionError(f"Invalid filter format: {request.filter}")
        else:
            raise Tool.ExecutionError("Either 'id' or 'filter' must be provided")
        
        if not items:
            raise Tool.ExecutionError(f"item not found in {request.table} with specified criteria")
        
        if len(items) > 1:
            raise Tool.ExecutionError(f"Multiple items found in {request.table} with specified criteria. Use get_items for multiple results.")
        
        # Convert to dict
        item_dict = items[0].model_dump()
        
        # Apply select if provided (parse comma-separated string)
        if request.select:
            select_fields = [f.strip() for f in request.select.split(',')]
            item_dict = {k: v for k, v in item_dict.items() if k in select_fields}
        
        return GetItemOutput(item=item_dict)

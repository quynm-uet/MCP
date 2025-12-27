"""Update one or more fields for a record in a table.

Updates an existing item. Identify the target via 'id' (primary key) or 'filter'. 
Provide only the fields to update in 'fields' object - unspecified fields remain unchanged.
"""

from typing import Optional, Type, Dict, Union
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

from mcp_core import Tool, InMemoryDatabase
from ..models import Account, ClientContact, Employee, ClientMeeting, ActionItem, Prospect


class UpdateItemInput(BaseModel):
    """Input model for update_item tool."""
    
    table: str = Field(..., description="Target table name", examples=["ActionItems"])
    id: Optional[str] = Field(None, description="Unique identifier of the record", examples=["AI-10001"])
    filter: Optional[str] = Field(None, description="OData filter string identifying the record to update", examples=["description eq 'Test action'"])
    item: Dict[str, Union[str, int, float, bool, None]] = Field(..., description="Fields to update on the record", examples=[{"description": "Updated action"}])


class UpdateItemOutput(BaseModel):
    """Output model for update_item tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    item: Dict[str, Union[str, int, float, bool, None]] = Field(..., description="The updated item")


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
        if not request.id and not request.filter:
            raise Tool.ExecutionError("Either 'id' or 'filter' must be provided")
        
        # Determine model class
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
        
        # Find the item to update
        all_items = db.get_all(model_class)
        
        if request.id:
            # Search by primary key
            items = [item for item in all_items if item.get_id() == request.id]
        else:
            # Parse OData filter string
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
        
        if not items:
            raise Tool.ExecutionError(f"item not found in {request.table} with specified criteria")
        
        if len(items) > 1:
            raise Tool.ExecutionError(f"Multiple items found in {request.table} with specified criteria. Cannot update.")
        
        # Get the item to update
        item = items[0]
        
        # Prepare updated data
        item_dict = item.model_dump()
        item_dict.update(request.item)
        
        # Auto-update updated_at timestamp if field exists
        if "updated_at" in model_class.model_fields:
            item_dict["updated_at"] = datetime.utcnow().isoformat() + "Z"
        
        # Create updated item
        try:
            updated_item = model_class(**item_dict)
            db.update(updated_item)
            return UpdateItemOutput(item=updated_item.model_dump())
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to update item: {str(e)}")

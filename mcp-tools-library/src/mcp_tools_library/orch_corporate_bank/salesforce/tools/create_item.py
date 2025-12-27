"""Create one or more new records in a specified table.

Inserts new item(s) into the target table using the provided field values.
Use 'fields' for a single record or 'items' array for batch creation.
"""

from typing import Optional, Type, List, Dict, Union
from pydantic import BaseModel, Field, ConfigDict
import uuid
from datetime import datetime

from mcp_core import Tool, InMemoryDatabase
from ..models import Account, ClientContact, Employee, ClientMeeting, ActionItem, Prospect


class CreateItemInput(BaseModel):
    """Input model for create_item tool."""
    
    table: str = Field(..., description="Target table name", examples=["ActionItems"])
    item: Optional[Dict[str, Union[str, int, float, bool, None]]] = Field(None, description="Field values for a single new record", examples=[{"name": "New Action Item"}])
    items: Optional[List[Dict[str, Union[str, int, float, bool, None]]]] = Field(None, description="Array of field objects for batch creation", examples=[[{"name": "New Action Item 1"}, {"name": "New Action Item 2"}]])


class CreateItemOutput(BaseModel):
    """Output model for create_item tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    item: Optional[Dict[str, Union[str, int, float, bool, None]]] = Field(None, description="The created item (when using 'item')")
    items: Optional[List[Dict[str, Union[str, int, float, bool, None]]]] = Field(None, description="Array of created items (when using 'items')")


class CreateItem(Tool):
    """Create one or more new records in a specified table."""
    
    @property
    def name(self) -> str:
        return "create_item"
    
    @property
    def description(self) -> str:
        return "Create one or more new records in a specified table"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateItemInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return CreateItemOutput
    
    def _generate_id(self, table: str) -> str:
        """Generate a unique ID for the given table."""
        prefixes = {
            "Accounts": "ACC-",
            "ClientContacts": "CC-",
            "Employees": "EMP-",
            "ClientMeetings": "MTG-",
            "ActionItems": "AI-",
            "Prospects": "PROS-"
        }
        prefix = prefixes.get(table, "ID-")
        return f"{prefix}{str(uuid.uuid4()).replace('-', '')[:8].upper()}"
    
    def _create_single_item(self, db: InMemoryDatabase, table: str, fields: Dict) -> Dict:
        """Create a single item and return its data."""
        # Determine model class
        if table == "Accounts":
            model_class = Account
            id_field = "account_id"
        elif table == "ClientContacts":
            model_class = ClientContact
            id_field = "client_employee_id"
        elif table == "Employees":
            model_class = Employee
            id_field = "employee_id"
        elif table == "ClientMeetings":
            model_class = ClientMeeting
            id_field = "meeting_id"
        elif table == "ActionItems":
            model_class = ActionItem
            id_field = "action_item_id"
        elif table == "Prospects":
            model_class = Prospect
            id_field = "prospect_id"
        else:
            raise Tool.ExecutionError(f"Unknown table: {table}")
        
        # Generate ID if not provided
        if id_field not in fields:
            fields[id_field] = self._generate_id(table)
        
        # Add timestamps if not provided
        now = datetime.utcnow().isoformat() + "Z"
        if "created_at" in model_class.model_fields and "created_at" not in fields:
            fields["created_at"] = now
        if "updated_at" in model_class.model_fields and "updated_at" not in fields:
            fields["updated_at"] = now
        
        # Create the item
        try:
            item = model_class(**fields)
            db.create(item)
            return item.model_dump()
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to create item: {str(e)}")
    
    async def run(self, db: InMemoryDatabase, request: CreateItemInput) -> CreateItemOutput:
        """Execute the tool logic."""
        if not request.item and not request.items:
            raise Tool.ExecutionError("Either 'item' or 'items' must be provided")
        
        if request.item and request.items:
            raise Tool.ExecutionError("Cannot use both 'item' and 'items' - choose one")
        
        if request.item:
            # Single item creation
            item_data = self._create_single_item(db, request.table, request.item)
            return CreateItemOutput(item=item_data)
        else:
            # Batch creation
            items_data = []
            for item_fields in request.items:
                item_data = self._create_single_item(db, request.table, item_fields)
                items_data.append(item_data)
            return CreateItemOutput(items=items_data)
